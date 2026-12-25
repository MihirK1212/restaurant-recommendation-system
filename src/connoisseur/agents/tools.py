from __future__ import annotations

from connoisseur.services.lookup import LookupService
from connoisseur.services.search import SearchService

_lookup = LookupService()
_search = SearchService()


def semantic_search(query: str, k: int = 8) -> str:
    return _search.semantic_search(query, k=k)


def get_restaurant_info(name: str) -> str:
    return _lookup.get_restaurant_info(name)


def get_review(restaurant_name: str) -> str:
    return _lookup.get_review(restaurant_name)