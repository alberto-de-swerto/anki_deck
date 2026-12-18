from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from io import BytesIO
import json
import sqlite3
from zipfile import ZipFile

from fastapi.testclient import TestClient
import pytest

from api.main import app

client = TestClient(app)


def payload(word="warbler", translation="пеночка"):
    return {"name": "Field notes", "cards": [{"word": word, "word_translation": translation,
                                              "context_sentence": "In the <canopy>."}]}


def notes(result):
    assert result.status_code == 200
    with ZipFile(BytesIO(result.content)) as archive, closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(archive.read("collection.anki2"))
        assert json.loads(archive.read("media")) == {}
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        return db.execute("SELECT guid, flds FROM notes").fetchall()


def test_exports_are_request_local():
    words = ["warbler", "clearing", "trail", "stream"]
    with ThreadPoolExecutor(len(words)) as pool:
        results = list(pool.map(lambda w: notes(client.post("/api/export", json=payload(w))), words))
    assert [r[0][1].split("\x1f")[0] for r in results] == words
    assert all(len(r) == 1 for r in results)


def test_edits_keep_note_identity_and_escape_html():
    first = notes(client.post("/api/export", json=payload()))
    second = notes(client.post("/api/export", json=payload(translation="певчая птица")))
    assert first[0][0] == second[0][0]
    assert second[0][1].split("\x1f")[2:4] == ["In the &lt;canopy&gt;.", "певчая птица"]


@pytest.mark.parametrize("data", [{}, {"name": "Empty", "cards": []}, payload(translation=" "),
                                  {"name": "D", "cards": payload()["cards"] * 2}])
def test_export_rejects_unusable_decks(data):
    assert client.post("/api/export", json=data).status_code == 422


def test_generation_without_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    response = client.post("/api/wordlist/post", json={"unknown_words": ["birch"], "known_words": [],
                           "count": 10, "context_sentences": ["A birch tree."]})
    assert response.status_code == 503
    assert client.get("/api").status_code == 200


def test_replacing_one_card_keeps_other_review_edits(monkeypatch):
    from api.cards import Card, csv_text
    from api import generation
    kept = Card(word="birch", word_translation="берёза", context_sentence='First; "quoted"\nline.')
    old = Card(word="trail", word_translation="тропа")
    new = old.model_copy(update={"sentence1": "A narrow trail."})
    monkeypatch.setattr(generation, "generate", lambda *args: [new])
    data = {"csv_text": csv_text([kept, old]), "marked_words": ["trail"], "known_words": [],
            "count": 8, "context_sentences": ["A new trail."]}
    assert client.post("/api/regenerate_patch", json=data).text == csv_text([kept, new])


def test_generation_retries_only_the_malformed_batch(monkeypatch):
    import sys
    from types import SimpleNamespace
    from api.cards import Card

    calls = []

    def provider(words, known, count, contexts):
        calls.append(words)
        if len(calls) == 1:
            raise ValueError("Incomplete batch")
        return [Card(word=w, word_translation="слово", context_sentence=c) for w, c in zip(words, contexts)]

    monkeypatch.setitem(sys.modules, "api.gpt", SimpleNamespace(generate_batch=provider))
    monkeypatch.setenv("OPENAI_API_KEY", "local-test")
    words = [f"word{i}" for i in range(13)]
    data = {"unknown_words": words, "known_words": [], "count": 8, "context_sentences": words}
    response = client.post("/api/wordlist/post", json=data)
    assert response.status_code == 200
    assert [len(batch) for batch in calls] == [12, 12, 1]
    assert response.text.count("\r\n") == 14
