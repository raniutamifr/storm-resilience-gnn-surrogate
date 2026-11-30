"""Download the public benchmark package from Zenodo, verify its checksum and extract it.

    python scripts/fetch_zenodo.py            # -> data/zenodo/

Record: https://doi.org/10.5281/zenodo.24671890 (CC BY 4.0)
Contents: IEEE 14-bus and IEEE 300-bus datasets (12,000 scenarios each), saved test predictions of all models,
and the evaluation scripts that reproduce the tables and figures of the manuscript. The package does not contain
training code, trained models or utility data.
"""
import argparse
import hashlib
import sys
import urllib.request
import zipfile
from pathlib import Path

RECORD = "24671890"
FILE = "Mathematics4719328_data_and_predictions.zip"
MD5 = "9cc06e9d8225997bd8d78437e87e07f6"
URL = f"https://zenodo.org/records/{RECORD}/files/{FILE}?download=1"
ROOT = Path(__file__).resolve().parents[1]


def md5sum(path: Path, block: int = 1 << 20) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(block), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(ROOT / "data" / "zenodo"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    zpath = out / FILE
    if not zpath.exists():
        print(f"downloading {URL}")
        urllib.request.urlretrieve(URL, zpath)
    got = md5sum(zpath)
    if got != MD5:
        sys.exit(f"checksum mismatch: {got} != {MD5}; delete {zpath} and try again")
    print(f"md5 ok ({MD5})")
    with zipfile.ZipFile(zpath) as z:
        for name in z.namelist():  # refuse paths that would escape the output folder
            if name.startswith("/") or ".." in Path(name).parts:
                sys.exit(f"unsafe path in archive: {name}")
        z.extractall(out)
    print(f"extracted to {out}; start with the README.md inside the package")


if __name__ == "__main__":
    main()
