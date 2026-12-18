"""The reviewed card is the export contract shared by both editors."""
import csv
from contextlib import closing
from itertools import count
import sqlite3
import time
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256
from html import escape
from io import BytesIO, StringIO
from typing import Annotated

import genanki
from pydantic import BaseModel, Field, StringConstraints

Text = Annotated[str, StringConstraints(strip_whitespace=True, max_length=4000)]
RequiredText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class Card(BaseModel):
    word: RequiredText
    lemma: Text = ""
    context_sentence: Text = ""
    word_translation: RequiredText
    sentence1: Text = ""
    sentence1_translation: Text = ""


class Deck(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    cards: list[Card] = Field(min_length=1, max_length=500)


def csv_text(cards: list[Card]) -> str:
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(Card.model_fields), delimiter=";")
    writer.writeheader()
    writer.writerows(card.model_dump() for card in cards)
    return output.getvalue()


MODEL = genanki.Model(
    1873249612, "AnkiGen · Context",
    fields=[{"name": name} for name in Card.model_fields],
    templates=[{
        "name": "Word in context",
        "qfmt": '<main><small>ENGLISH</small><h1>{{word}}</h1><p>{{context_sentence}}</p>{{tts en_US:word}}</main>',
        "afmt": '{{FrontSide}}<hr id="answer"><h2>{{word_translation}}</h2>'
                '{{#lemma}}<small>{{lemma}}</small>{{/lemma}}'
                '{{#sentence1}}<p>{{sentence1}}<br>{{sentence1_translation}}</p>{{/sentence1}}',
    }],
    css=".card{font:18px/1.5 Georgia,serif;text-align:center;padding:1.6em}"
        "small{font:12px sans-serif;letter-spacing:.1em}hr{width:3em;border:1px solid #718569}",
)


def apkg_bytes(payload: Deck) -> bytes:
    deck_id = (int.from_bytes(sha256(payload.name.encode()).digest()[:4], "big") % (1 << 30)) + (1 << 30)
    deck = genanki.Deck(deck_id, payload.name)
    seen = set()
    for card in payload.cards:
        identity = card.word.casefold()
        if identity in seen:
            raise ValueError(f"Duplicate word in deck: {card.word}")
        seen.add(identity)
        fields = [escape(value).replace("\n", "<br>") for value in card.model_dump().values()]
        deck.add_note(genanki.Note(
            model=MODEL, fields=fields,
            guid=genanki.guid_for(str(deck_id), identity),
        ))
    output = BytesIO()
    # genanki's file writer leaves its temporary SQLite file on disk.
    # Build the same standard collection in a request-local memory database.
    now = time.time()
    with closing(sqlite3.connect(":memory:")) as connection:
        genanki.Package(deck).write_to_db(connection.cursor(), now, count(int(now * 1000)))
        connection.commit()
        with ZipFile(output, "w", ZIP_DEFLATED) as archive:
            archive.writestr("collection.anki2", connection.serialize())
            archive.writestr("media", "{}")
    return output.getvalue()
