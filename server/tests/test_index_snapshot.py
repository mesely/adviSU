"""The prepared index must equal the one built live, and must never serve other data."""
from __future__ import annotations

import pickle
from pathlib import Path

import pytest

from modules import index_snapshot, lab_retriever, source_links

QUESTIONS = ["CS 412 course project", "CS mezuniyet için temel bilim şartı", "IE suggested plan third year"]


@pytest.fixture(scope="module")
def snapshot(tmp_path_factory) -> Path:
    path = tmp_path_factory.mktemp("snapshot") / "bm25f.pkl"
    index_snapshot.write(path)
    return path


@pytest.fixture
def empty_state(monkeypatch):
    monkeypatch.setattr(lab_retriever, "_STATE", {})
    monkeypatch.setattr(lab_retriever, "ENABLE_DENSE", False)
    monkeypatch.setattr(source_links, "_INDEX", {})


def _ranking():
    return [
        [(doc.metadata["chunk_id"], doc.page_content) for doc in lab_retriever.lab_search(q, top_k=20)]
        for q in QUESTIONS
    ]


def test_prepared_index_gives_the_same_ranking_and_links(snapshot, empty_state, monkeypatch):
    monkeypatch.setenv("ADVISU_INDEX_SNAPSHOT", str(snapshot))
    assert index_snapshot.preload() is True
    prepared, links = _ranking(), dict(source_links._index())
    lab_retriever._STATE.clear()
    source_links._INDEX.clear()
    assert prepared == _ranking()
    assert links == source_links._index()


def test_snapshot_of_other_data_is_ignored(snapshot, empty_state, monkeypatch, tmp_path):
    stale = tmp_path / "stale.pkl"
    with snapshot.open("rb") as source, stale.open("wb") as target:
        pickle.load(source)
        pickle.dump("another stamp", target)
        target.write(source.read())
    monkeypatch.setenv("ADVISU_INDEX_SNAPSHOT", str(stale))
    assert index_snapshot.preload() is False
    assert lab_retriever._STATE == {} and source_links._INDEX == {}


@pytest.mark.parametrize("content", [None, b"not a pickle"])
def test_missing_or_broken_snapshot_does_not_stop_the_server(content, empty_state, monkeypatch, tmp_path):
    path = tmp_path / "bm25f.pkl"
    if content is not None:
        path.write_bytes(content)
    monkeypatch.setenv("ADVISU_INDEX_SNAPSHOT", str(path))
    assert index_snapshot.preload() is False
    assert lab_retriever._STATE == {}
