"""Ready-made lookup structures, prepared when the Docker image is built.

Building the BM25F index and the source-link table takes about 6 seconds of CPU time on a laptop
and about a minute on a small shared instance, where it used to happen inside the first question
after every wake-up. The image build therefore runs ``python -m modules.index_snapshot <file>``
and the server loads that file at start-up (``ADVISU_INDEX_SNAPSHOT``), in about 0.2 seconds.

The snapshot holds exactly what the live code would build, so rankings are identical. It carries a
stamp of the data files and of the code that builds it; with another stamp, or without the file,
the server ignores it and builds the structures on first use as before.

The file is a pickle: load only one that this image produced, never an uploaded or downloaded one.
"""

from __future__ import annotations

import gc
import hashlib
import os
import pickle
import sys
from pathlib import Path
from typing import Any

from logger import logger

_DATA_FOLDERS = (
    "degree_requirements", "minors", "suggested_programs", "syllabi", "schedule", "prerequisites",
)
_CODE_FILES = (
    "retrieval_lab/corpus.py", "retrieval_lab/sparse.py", "retrieval_lab/text.py",
    "modules/source_links.py",
)
_SERVER_ROOT = Path(__file__).resolve().parents[1]


def stamp(data_dir: Path) -> str:
    """Digest of every file the snapshot is made from."""
    digest = hashlib.blake2b(digest_size=16)
    files = [(name, _SERVER_ROOT / name) for name in _CODE_FILES]
    for folder in _DATA_FOLDERS:
        files.extend(
            (path.relative_to(data_dir).as_posix(), path)
            for path in sorted((data_dir / folder).rglob("*.jsonl"))
        )
    for name, path in files:
        digest.update(f"{name}\0{path.stat().st_size}\0".encode())
        with path.open("rb") as handle:
            while block := handle.read(1 << 18):  # small blocks: the server has little memory
                digest.update(block)
    return digest.hexdigest()


def write(path: Path) -> None:
    from modules import source_links
    from retrieval_lab.corpus import DATA_DIR, load_corpus
    from retrieval_lab.sparse import BM25FIndex
    from retrieval_lab.text import tokenize_v2

    corpus = load_corpus(DATA_DIR)
    if not len(corpus):
        raise RuntimeError(f"no corpus in {DATA_DIR}")
    _ = corpus.fingerprint  # cached on the object, so it is stored too
    payload = {
        "corpus": corpus,
        "index": BM25FIndex(corpus, tokenizer=tokenize_v2),
        "source_links": source_links.build_index(DATA_DIR),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        # Two records, so the stamp is checked before the large one is loaded.
        pickle.dump(stamp(DATA_DIR), handle)
        pickle.dump(payload, handle, protocol=pickle.HIGHEST_PROTOCOL)


def read(path: Path) -> dict[str, Any] | None:
    """The snapshot, or None when it is missing or was made from other data or code."""
    from retrieval_lab.corpus import DATA_DIR

    if not path.is_file():
        logger.warning("index snapshot %s is missing; the index is built on first use", path)
        return None
    with path.open("rb") as handle:
        if pickle.load(handle) != stamp(DATA_DIR):
            logger.warning(
                "index snapshot %s does not match the data; the index is built on first use", path
            )
            return None
        collecting = gc.isenabled()
        gc.disable()  # hundreds of thousands of new objects, none of them garbage
        try:
            return pickle.load(handle)
        finally:
            if collecting:
                gc.enable()


def preload() -> bool:
    """Load the snapshot named by ``ADVISU_INDEX_SNAPSHOT``. Never fails: the lazy path remains."""
    configured = os.getenv("ADVISU_INDEX_SNAPSHOT", "").strip()
    if not configured:
        return False
    from modules import lab_retriever, source_links

    try:
        payload = read(Path(configured))
        if payload is None:
            return False
        source_links.prime(payload["source_links"])
        lab_retriever.prime(payload["corpus"], payload["index"])
    except Exception:
        logger.exception("index snapshot could not be used; the index is built on first use")
        return False
    logger.info("index snapshot loaded (%d chunks)", len(payload["corpus"]))
    return True


if __name__ == "__main__":
    target = Path(sys.argv[1])
    write(target)
    print(f"adviSU: index snapshot written to {target} ({target.stat().st_size / 1e6:.0f} MB)")
