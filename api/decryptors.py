"""New prototype records use JSON. Older databases contain pickled lists."""
from io import BytesIO
import json
import pickle


class ListUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        raise pickle.UnpicklingError("Expected primitive list values")


def decode_blob(data):
    if data is None:
        return None
    try:
        values = json.loads(data)
    except (UnicodeDecodeError, json.JSONDecodeError):
        values = ListUnpickler(BytesIO(data)).load()
    return values if isinstance(values, list) else None


def array_to_blob(array):
    return json.dumps(array, ensure_ascii=False).encode()
