from __future__ import annotations

import json

from connoisseur.stores.data import DataStore


class LookupService:
    def __init__(self, store: DataStore | None = None) -> None:
        self.store = store or DataStore()

    def get_restaurant_info(self, name: str) -> str:
        matches = self.store.find_restaurants_by_name(name)
        if not matches:
            return json.dumps({"status": "not_found", "name": name})
        return json.dumps(
            {
                "status": "found",
                "results": [m.model_dump() for m in matches],
            },
            indent=2,
        )

    def recommend_by_vibe(self, vibe: str) -> str:
        matches = self.store.search_restaurants_by_vibe(vibe)
        return json.dumps(
            {"vibe": vibe, "results": [m.model_dump() for m in matches]},
            indent=2,
        )

    def get_review(self, restaurant_name: str) -> str:
        review = self.store.find_review_by_restaurant_name(restaurant_name)
        if not review:
            return json.dumps({"status": "not_found", "restaurant": restaurant_name})
        return json.dumps({"status": "found", "review": review.model_dump()}, indent=2)

    def get_recipe(self, name: str) -> str:
        name_l = name.lower()
        for rec in self.store.list_recipes():
            if name_l in rec.name.lower():
                return json.dumps(rec.model_dump(), indent=2)
        return json.dumps({"status": "not_found", "name": name})