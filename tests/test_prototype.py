import pickle
from fastapi.testclient import TestClient

from api import database_preparation
from api.decryptors import decode_blob
from api.fast_api import app


def test_old_lists_remain_readable():
    assert decode_blob(pickle.dumps(["one", "two"])) == ["one", "two"]


def test_legacy_routes_use_an_isolated_database(tmp_path, monkeypatch):
    monkeypatch.setattr(database_preparation, "data_file", str(tmp_path / "test.db"))
    with TestClient(app) as client:
        for _ in range(2):
            assert client.post("/user/post/test/local-fixture").status_code == 200
        assert client.get("/user/get", params={"login": "test"}).json()["id"] == 1
        client.post("/deck/post", params=[("user_id", 1), ("cards", 4), ("cards", 5)])
        assert client.get("/deck/get?deck_id=1").json()["cards"] == [4, 5]
        client.post("/card/post", params={"word_id": 1, "sentences": "An example."})
        assert client.get("/card/get?card_id=1").json()["sentences"] == ["An example."]
        client.post("/word/post", params={"word": "trail", "context_sentence": "A trail.", "mode": "known", "user_id": 1})
        assert client.get("/word/get_by_word?word=trail").json()["word_id"] == 1
        assert client.get("/word/get_by_id?word_id=1").json()["word"] == "trail"
        assert client.request("GET", "/wordlist/get", json={"wordlist": ["trail", "birch"]}).json() == {"trail": "known", "birch": "none"}
