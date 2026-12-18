import os

from fastapi import HTTPException
from lyricsgenius import Genius
from requests.exceptions import RequestException


def get_genius_text(artist_name, song_title):
    client = Genius(os.environ["GENIUS_ACCESS_TOKEN"], timeout=10, retries=0, verbose=False)
    client.remove_section_headers = True
    client.skip_non_songs = True
    try:
        song = client.search_song(title=song_title, artist=artist_name)
    except RequestException as exc:
        raise HTTPException(502, "Сервис поиска песен недоступен.") from exc
    if not song:
        raise HTTPException(404, "Песня не найдена.")
    return song.lyrics.split("Lyrics", 1)[-1].strip()
