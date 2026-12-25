from __future__ import annotations

from connoisseur.rag.index import VectorIndex
from connoisseur.stores.data import DataStore


def main() -> None:
    store = DataStore()
    VectorIndex().rebuild_all(store)
    print(store.dump_stats())


if __name__ == "__main__":
    main()