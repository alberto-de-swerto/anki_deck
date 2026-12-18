from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

Word = Annotated[str, StringConstraints(min_length=1, max_length=160, strip_whitespace=True)]
Context = Annotated[str, StringConstraints(max_length=4000)]


class WordListRequest(BaseModel):
    unknown_words: list[Word] = Field(min_length=1, max_length=180)
    known_words: list[Word] = Field(max_length=3000)
    count: int = Field(ge=5, le=20)
    context_sentences: list[Context] = Field(max_length=180)


class RegenerationPatchRequest(BaseModel):
    csv_text: str = Field(max_length=2_000_000)
    marked_words: list[Word] = Field(min_length=1, max_length=180)
    known_words: list[Word] = Field(max_length=3000)
    count: int = Field(ge=5, le=20)
    context_sentences: list[Context] = Field(max_length=180)


class GeniusRequest(BaseModel):
    query: str = Field(min_length=3, max_length=250)


class WordListGet(BaseModel):
    wordlist: list[Word]
