from __future__ import annotations

import sys
from pathlib import Path

SERVER_ROOT = Path(__file__).resolve().parents[1]
if str(SERVER_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVER_ROOT))

from modules import load_vectorstore


def test_opening_the_store_does_not_load_the_encoder(monkeypatch, tmp_path):
    loaded: list[str] = []

    class FakeModel:
        def embed_query(self, text):
            return [0.0, 1.0]

        def embed_documents(self, texts):
            return [[0.0, 1.0] for _ in texts]

    monkeypatch.setattr(load_vectorstore, "CHROMA_PERSIST_DIR", str(tmp_path))
    monkeypatch.setattr(load_vectorstore, "get_embedding_model", lambda: loaded.append("model") or FakeModel())
    store = load_vectorstore.get_vectorstore()
    assert loaded == []
    store.add_texts(["CS 306"], ids=["1"])
    assert store.similarity_search("CS 306", k=1)[0].page_content == "CS 306"
    assert loaded
