"""Fetch one pinned upstream source archive or published Python wheel for the controls."""
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

revision, destination = sys.argv[1], Path(sys.argv[2])
destination.mkdir(exist_ok=True)
if revision in {"3.2.9", "3.3.0"}:
    release = json.load(urllib.request.urlopen(f"https://pypi.org/pypi/Cython/{revision}/json"))
    wheel, = [row for row in release["urls"] if row["filename"].endswith("-py3-none-any.whl")]
    target = destination / wheel["filename"]
    url = wheel["url"]
    digest = {"3.2.9":"a2b0e87f6b80790c929308ca0831d686f7a180feab684fe8cd4a4380bd96aaca","3.3.0":"9b24b5c8cd536946b62086fcafee6d5509d3f549f72d553d2336af87ffbe0da1"}[revision]
    urllib.request.urlretrieve(url, target)
    assert hashlib.sha256(target.read_bytes()).hexdigest() == digest
else:
    assert len(revision) == 40 and all(c in "0123456789abcdef" for c in revision)
    target = destination / "source.tar.gz"
    urllib.request.urlretrieve(f"https://codeload.github.com/cython/cython/tar.gz/{revision}", target)
print(target.name)
