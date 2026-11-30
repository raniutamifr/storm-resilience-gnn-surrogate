import hashlib
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("fetch", Path(__file__).resolve().parents[1] / "scripts" / "fetch_zenodo.py")
fetch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch)


def test_md5sum_matches_hashlib(tmp_path):
    p = tmp_path / "x.bin"
    p.write_bytes(b"abc" * 1000)
    assert fetch.md5sum(p, block=7) == hashlib.md5(b"abc" * 1000).hexdigest()


def test_record_constants():
    assert fetch.RECORD in fetch.URL and fetch.FILE in fetch.URL and len(fetch.MD5) == 32
