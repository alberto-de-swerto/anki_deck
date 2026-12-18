"""Optional network integrations, loaded only when a configured route is called."""
import csv
import os
from io import StringIO

from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse

from .cards import Card, csv_text
from .models import GeniusRequest, RegenerationPatchRequest, WordListRequest

router = APIRouter()


def generate(words, known_words, count, contexts):
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(503, "Для AI-режима нужен OPENAI_API_KEY. Мастерская работает без ключа.")
    if not words or len(words) != len(contexts):
        raise HTTPException(422, "Для каждого выбранного слова нужен контекст.")
    try:
        from .gpt import generate_batch
    except (ImportError, OSError) as exc:
        raise HTTPException(503, "Установите зависимости из api/requirements-ai.txt.") from exc
    cards = []
    for start in range(0, len(words), 12):
        batch = words[start:start + 12]
        try:
            batch_contexts = contexts[start:start + 12]
            try:
                result = generate_batch(batch, known_words, count, batch_contexts)
            except ValueError:
                result = generate_batch(batch, known_words, count, batch_contexts)
            cards.extend(result)
        except (RuntimeError, ValueError) as exc:
            raise HTTPException(502, "Не удалось получить полный набор примеров. Попробуйте ещё раз.") from exc
    return cards


@router.post("/wordlist/post", response_class=PlainTextResponse)
def wordlist(payload: WordListRequest):
    return csv_text(generate(payload.unknown_words, payload.known_words, payload.count, payload.context_sentences))


@router.post("/regenerate_patch", response_class=PlainTextResponse)
def regenerate(payload: RegenerationPatchRequest):
    try:
        cards = [Card(**row) for row in csv.DictReader(StringIO(payload.csv_text), delimiter=";")]
    except (TypeError, ValueError, csv.Error) as exc:
        raise HTTPException(422, "Некорректный CSV.") from exc
    updated = generate(payload.marked_words, payload.known_words, payload.count, payload.context_sentences)
    replacements = dict(zip(payload.marked_words, updated))
    return csv_text([replacements.get(card.word, card) for card in cards])


@router.post("/fetch-music/post", response_class=PlainTextResponse)
def lyrics(payload: GeniusRequest):
    artist, sep, title = payload.query.partition(" - ")
    if not sep or not artist.strip() or not title.strip():
        raise HTTPException(422, "Введите исполнителя и название через « - ».")
    if not os.getenv("GENIUS_ACCESS_TOKEN"):
        raise HTTPException(503, "Для поиска песен нужен GENIUS_ACCESS_TOKEN.")
    try:
        from .genius import get_genius_text
    except ImportError as exc:
        raise HTTPException(503, "Установите зависимости из api/requirements-ai.txt.") from exc
    return get_genius_text(artist.strip(), title.strip())
