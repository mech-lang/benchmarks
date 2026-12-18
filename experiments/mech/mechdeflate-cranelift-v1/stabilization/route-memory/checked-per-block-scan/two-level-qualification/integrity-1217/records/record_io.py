"""Strict parsers shared by the parity replay and new, independently pinned runs."""
import csv
import hashlib
import io
import json
from pathlib import Path
import zlib


def need(test, message):
    if not test:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path, pin=None):
    need(path.is_file() and not path.is_symlink(), f"not a plain file {path}")
    data = path.read_bytes()
    need(pin is None or sha(data) == pin, f"wrong digest {path}")
    return data


def unique(pairs):
    result = dict(pairs)
    need(len(result) == len(pairs), "duplicate JSON key")
    return result


def load(path, pin=None):
    return json.loads(read(path, pin), object_pairs_hook=unique)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":"))


def same(actual, wanted, label):
    # True, 1 and 1.0 must remain distinct.
    need(canonical(actual) == canonical(wanted), label)


def table(path, pin=None):
    rows = csv.reader(io.StringIO(read(path, pin).decode(), newline=""), strict=True)
    keys = next(rows, [])
    need(bool(keys) and len(keys) == len(set(keys)), "missing or repeated column")
    return [dict(zip(keys, row, strict=True)) for row in rows]


def inventory(folder, names):
    need(folder.is_dir() and not folder.is_symlink(), f"bad directory {folder}")
    need({f.name for f in folder.iterdir()} == set(names), f"inventory {folder}")


def inflate(body, source):
    d = zlib.decompressobj(-15)
    try:
        data = d.decompress(body, len(source)+1)
    except zlib.error as e:
        raise ValueError("invalid raw DEFLATE") from e
    need(data == source and d.eof and not d.unconsumed_tail and not d.unused_data,
         "wrong bytes, incomplete stream or trailing data")
