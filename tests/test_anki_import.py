from pathlib import Path

from anki.collection import Collection
from anki.import_export_pb2 import ImportAnkiPackageRequest

from api.cards import Card, Deck, apkg_bytes


def test_import_and_update_the_published_sample(tmp_path):
    collection = Collection(str(tmp_path / "test.anki2"))
    try:
        sample = Path(__file__).resolve().parents[1] / "docs/preview/at-first-light.apkg"
        collection.import_anki_package(ImportAnkiPackageRequest(package_path=str(sample)))
        assert collection.card_count() == 8

        revised = tmp_path / "edition.apkg"
        revised.write_bytes(apkg_bytes(Deck(name="At first light", cards=[
            Card(word="warbler", word_translation="лесная птица")
        ])))
        request = ImportAnkiPackageRequest(package_path=str(revised))
        request.options.update_notes = 1  # Always update matching notes, even within the same second.
        collection.import_anki_package(request)
        assert collection.card_count() == 8
        matches = collection.find_notes("word:warbler")
        assert len(matches) == 1
        assert collection.get_note(matches[0])["word_translation"] == "лесная птица"
    finally:
        collection.close()
