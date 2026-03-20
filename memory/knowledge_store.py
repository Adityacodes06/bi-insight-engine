import json
import os

STORE_PATH = "memory/knowledge_store.json"

def _load_store():
    if os.path.exists(STORE_PATH):
        with open(STORE_PATH, "r") as f:
            return json.load(f)
    return []

def _save_store(store):
    with open(STORE_PATH, "w") as f:
        json.dump(store, f, indent=2)

def save_insight(query: str, insight: str):
    store = _load_store()
    store.append({"query": query, "insight": insight})
    _save_store(store)

def search_similar(query: str, top_k: int = 3):
    store = _load_store()
    if not store:
        return []
    query_words = set(query.lower().split())
    scored = []
    for entry in store:
        entry_words = set(entry["query"].lower().split())
        score = len(query_words & entry_words)
        scored.append((score, entry))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [entry for _, entry in scored[:top_k]]