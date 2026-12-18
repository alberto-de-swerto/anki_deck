"""Compatibility entry point for the original local SQLite prototype."""
from contextlib import asynccontextmanager, contextmanager
import sqlite3

from fastapi import FastAPI, Query
from fastapi.responses import PlainTextResponse

from . import database_preparation as database
from .decryptors import array_to_blob, decode_blob
from .generation import wordlist
from .main import app as studio
from .models import WordListGet, WordListRequest

@asynccontextmanager
async def lifespan(app):
    database.prepare_db()
    yield


app = FastAPI(title="AnkiGen · local prototype", lifespan=lifespan)


@contextmanager
def connection():
    con = sqlite3.connect(database.data_file)
    con.row_factory = sqlite3.Row
    try:
        with con:
            yield con
    finally:
        con.close()


@app.get("/user/get")
def get_user(login: str):
    with connection() as con:
        row = con.execute("SELECT user_id FROM user WHERE login = ?", (login,)).fetchone()
    return {"id": row[0] if row else None, "login": login}


@app.post("/user/post/{login}/{encrypted_password}", deprecated=True)
def post_user(login: str, encrypted_password: str):
    with connection() as con:
        inserted = con.execute("INSERT OR IGNORE INTO user(login,encrypted_password) VALUES (?,?)",
                               (login, encrypted_password)).rowcount
    return {"status": "ok"} if inserted else {"status": "ok", "text": f'Login "{login}" already exists.'}


@app.get("/deck/get")
def get_deck(deck_id: int):
    with connection() as con:
        row = con.execute("SELECT cards,user_id FROM decks WHERE deck_id=?", (deck_id,)).fetchone()
    return {"deck_id": deck_id, "cards": decode_blob(row["cards"]) if row else None,
            "user_id": row["user_id"] if row else None}


@app.post("/deck/post")
def post_deck(user_id: int, cards: list[int] = Query()):
    with connection() as con:
        con.execute("INSERT INTO decks(user_id,cards) VALUES (?,?)", (user_id, array_to_blob(cards)))
    return {"status": "ok"}


@app.get("/card/get")
def get_card(card_id: int):
    with connection() as con:
        row = con.execute("SELECT sentences,word_id FROM cards WHERE card_id=?", (card_id,)).fetchone()
    return {"card_id": card_id, "word_id": row["word_id"] if row else None,
            "sentences": decode_blob(row["sentences"]) if row else None}


@app.post("/card/post")
def post_card(word_id: int, sentences: list[str] = Query()):
    with connection() as con:
        con.execute("INSERT INTO cards(word_id,sentences) VALUES (?,?)", (word_id, array_to_blob(sentences)))
    return {"status": "ok"}


@app.get("/word/get_by_word")
def get_by_word(word: str):
    with connection() as con:
        row = con.execute("SELECT * FROM words WHERE word=? ORDER BY word_id DESC LIMIT 1", (word,)).fetchone()
    return dict(row) if row else {"word": word, "word_id": None, "context_sentence": None, "user_id": None}


@app.get("/word/get_by_id")
def get_by_id(word_id: int):
    with connection() as con:
        row = con.execute("SELECT * FROM words WHERE word_id=?", (word_id,)).fetchone()
    return dict(row) if row else {"word_id": word_id, "word": None, "context_sentence": None, "user_id": None}


def insert_word(con, word, context, user_id, mode):
    inserted = con.execute("INSERT INTO words(word,context_sentence,user_id) VALUES (?,?,?)",
                           (word, context, user_id))
    table = {"known": "known_words", "unknown": "unknown_words"}.get(mode, "unwanted_words")
    con.execute(f"INSERT INTO {table}(word_id) VALUES (?)", (inserted.lastrowid,))


@app.post("/word/post")
def post_word(word: str, context_sentence: str, user_id: int, mode: str):
    with connection() as con:
        insert_word(con, word, context_sentence, user_id, mode)
    return {"status": "ok"}


@app.get("/wordlist/get")
def get_wordlist(payload: WordListGet):
    with connection() as con:
        states = {}
        for word in payload.wordlist:
            row = con.execute("""
                SELECT CASE WHEN k.word_id IS NOT NULL THEN 'known'
                            WHEN u.word_id IS NOT NULL THEN 'unknown' ELSE 'none' END
                FROM words w LEFT JOIN known_words k USING (word_id)
                LEFT JOIN unknown_words u USING (word_id)
                WHERE w.word=? ORDER BY w.word_id DESC LIMIT 1""", (word,)).fetchone()
            states[word] = row[0] if row else "none"
    return states


@app.post("/wordlist/post")
def generate_and_store(payload: WordListRequest):
    result = wordlist(payload)
    with connection() as con:
        for word in payload.known_words:
            insert_word(con, word, "", 0, "known")
        for word, context in zip(payload.unknown_words, payload.context_sentences):
            insert_word(con, word, context, 0, "unknown")
    return PlainTextResponse(result)


app.mount("/", studio)
