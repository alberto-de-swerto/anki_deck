import csv
from functools import lru_cache
from io import StringIO
import json
import re

from openai import APIError, OpenAI
import spacy

from .cards import Card


@lru_cache(maxsize=1)
def language_model():
    return spacy.load("en_core_web_sm")


def generate_batch(words, known_words, count, contexts):
    nlp = language_model()
    instructions = (
        "Create one English–Russian flashcard per input word, in order. "
        "Return semicolon-delimited CSV, without header or markdown, with columns "
        "input_word, Russian translation, English example, Russian example translation. "
        f"Use the input word in an English example of {count} words. "
        "Use the supplied context to select its sense and prefer familiar vocabulary."
    )
    inputs = {"vocabulary": list(zip(words, contexts)), "familiar": known_words}
    try:
        completion = OpenAI(timeout=30, max_retries=1).chat.completions.create(
            model="gpt-4o-mini", messages=[
                {"role": "system", "content": instructions},
                {"role": "user", "content": json.dumps(inputs, ensure_ascii=False)},
            ],
        )
    except APIError as exc:
        raise RuntimeError("Generation service failed") from exc
    text = completion.choices[0].message.content or ""
    rows = list(csv.reader(StringIO(text.strip()), delimiter=";"))
    if len(rows) != len(words):
        raise ValueError("Incomplete batch")
    cards = []
    for word, context, row in zip(words, contexts, rows):
        if len(row) != 4 or row[0].strip().casefold() != word.casefold():
            raise ValueError("Unexpected word")
        _, translation, sentence, translated = [field.strip() for field in row]
        if not translated or len(re.findall(r"[A-Za-z]+(?:['’-][A-Za-z]+)*", sentence)) != count:
            raise ValueError("Invalid example length or missing translation")
        lemmas = [token.lemma_.casefold() for token in nlp(word)]
        sentence_lemmas = [token.lemma_.casefold() for token in nlp(sentence)]
        if not any(sentence_lemmas[i:i+len(lemmas)] == lemmas for i in range(len(sentence_lemmas))):
            raise ValueError("Example misses target word")
        cards.append(Card(word=word, lemma=" ".join(lemmas), context_sentence=context,
                          word_translation=translation, sentence1=sentence, sentence1_translation=translated))
    return cards
