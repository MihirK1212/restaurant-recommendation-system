from __future__ import annotations

import json

from connoisseur.rag.retrieve import Retriever
from connoisseur.schemas.rag import RetrievedHit
from connoisseur.stores.data import DataStore


class SearchService:
    def __init__(
        self,
        store: DataStore | None = None,
        retriever: Retriever | None = None,
    ) -> None:
        self.store = store or DataStore()
        self.retriever = retriever or Retriever()

    def semantic_search(self, query: str, k: int = 8) -> str:
        hits = self.retriever.retrieve_for_recommendation(
            query, k_restaurants=k, k_recipes=k
        )
        return json.dumps([h.model_dump() for h in hits], indent=2)

    def semantic_search_hits(self, query: str, k: int = 8) -> list[RetrievedHit]:
        return self.retriever.retrieve_for_recommendation(
            query, k_restaurants=k, k_recipes=k
        )