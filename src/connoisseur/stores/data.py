from __future__ import annotations

import json
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel

from connoisseur.config import PROCESSED_DIR, ensure_dirs
from connoisseur.schemas.entities import Recipe, Restaurant, Review

T = TypeVar("T", bound=BaseModel)


class DataStore:
    def __init__(self, directory: Path | None = None) -> None:
        if directory is None:
            ensure_dirs()
        self.directory = directory or PROCESSED_DIR
        self.directory.mkdir(parents=True, exist_ok=True)
        self.restaurants_path = self.directory / "restaurants.json"
        self.recipes_path = self.directory / "recipes.json"
        self.reviews_path = self.directory / "reviews.json"
        self.culinary_map_path = self.directory / "culinary-map.json"

    @staticmethod
    def _read(path: Path, model: type[T]) -> list[T]:
        if not path.is_file():
            return []
        with path.open(encoding="utf-8") as file:
            records = json.load(file)
        return [model.model_validate(record) for record in records]

    @staticmethod
    def _write(path: Path, records: list[BaseModel]) -> None:
        with path.open("w", encoding="utf-8") as file:
            json.dump(
                [record.model_dump(mode="json") for record in records],
                file,
                indent=2,
                ensure_ascii=False,
            )

    def list_restaurants(self) -> list[Restaurant]:
        return sorted(
            self._read(self.restaurants_path, Restaurant),
            key=lambda restaurant: restaurant.item_id,
        )

    def get_restaurant(self, item_id: int) -> Restaurant | None:
        return next(
            (
                restaurant
                for restaurant in self.list_restaurants()
                if restaurant.item_id == item_id
            ),
            None,
        )

    def find_restaurants_by_name(self, query: str) -> list[Restaurant]:
        query = query.lower().strip()
        return [
            restaurant
            for restaurant in self.list_restaurants()
            if query in restaurant.name.lower() or restaurant.name.lower() in query
        ]

    def search_restaurants_by_vibe(self, vibe: str) -> list[Restaurant]:
        vibe = vibe.lower().strip()
        matches = []
        for restaurant in self.list_restaurants():
            text = (
                restaurant.description + " " + " ".join(restaurant.vibes)
            ).lower()
            if vibe in text:
                matches.append(restaurant)
        return matches

    def list_recipes(self) -> list[Recipe]:
        return sorted(
            self._read(self.recipes_path, Recipe),
            key=lambda recipe: recipe.id,
        )

    def get_recipe(self, recipe_id: int) -> Recipe | None:
        return next(
            (recipe for recipe in self.list_recipes() if recipe.id == recipe_id),
            None,
        )

    def list_reviews(self) -> list[Review]:
        return sorted(
            self._read(self.reviews_path, Review),
            key=lambda review: review.review_id,
        )

    def get_reviews_for_restaurant(self, item_id: int) -> list[Review]:
        return [
            review for review in self.list_reviews() if review.item_id == item_id
        ]

    def find_review_by_restaurant_name(self, name: str) -> Review | None:
        restaurants = self.find_restaurants_by_name(name)
        if not restaurants:
            return None
        reviews = self.get_reviews_for_restaurant(restaurants[0].item_id)
        return reviews[0] if reviews else None

    def add_restaurant(self, restaurant: Restaurant) -> bool:
        records = self.list_restaurants()
        if any(record.item_id == restaurant.item_id for record in records):
            return False
        records.append(restaurant)
        self._write(self.restaurants_path, records)
        return True

    def add_recipe(self, recipe: Recipe) -> bool:
        records = self.list_recipes()
        if any(record.id == recipe.id for record in records):
            return False
        records.append(recipe)
        self._write(self.recipes_path, records)
        return True

    def add_review(self, review: Review) -> bool:
        records = self.list_reviews()
        if any(record.review_id == review.review_id for record in records):
            return False
        records.append(review)
        self._write(self.reviews_path, records)
        return True

    def set_recipe_caption(self, recipe_id: int, caption: str) -> bool:
        records = self.list_recipes()
        for index, recipe in enumerate(records):
            if recipe.id != recipe_id or recipe.image_description:
                continue
            records[index] = recipe.model_copy(
                update={"image_description": caption}
            )
            self._write(self.recipes_path, records)
            return True
        return False

    def save_culinary_map(self, paragraphs: list[str]) -> None:
        records = [
            {"item_id": 1_000_001 + index, "paragraph": paragraph}
            for index, paragraph in enumerate(paragraphs)
        ]
        with self.culinary_map_path.open("w", encoding="utf-8") as file:
            json.dump(records, file, indent=2, ensure_ascii=False)

    def list_culinary_map(self) -> list[dict[str, object]]:
        if not self.culinary_map_path.is_file():
            return []
        with self.culinary_map_path.open(encoding="utf-8") as file:
            return json.load(file)

    def dump_stats(self) -> dict[str, int]:
        return {
            "restaurants": len(self.list_restaurants()),
            "recipes": len(self.list_recipes()),
            "reviews": len(self.list_reviews()),
        }
