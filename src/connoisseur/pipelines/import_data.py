from __future__ import annotations

import argparse
import json
from pathlib import Path

from connoisseur.config import RAW_DIR, RECIPE_IMAGES_DIR, ensure_dirs
from connoisseur.utils import recipe_from_json, review_from_json
from connoisseur.stores.data import DataStore


def _load_json(path: Path) -> list | dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def import_all(store: DataStore | None = None) -> dict[str, int]:
    ensure_dirs()
    data = store or DataStore()
    counts = {"recipes": 0, "reviews": 0, "images": 0}

    recipes_path = RAW_DIR / "Recipes.json"
    if recipes_path.is_file():
        recipes = _load_json(recipes_path)
        for rec in recipes:
            rid = int(rec["id"])
            if data.get_recipe(rid):
                continue
            image_file = RECIPE_IMAGES_DIR / f"recipe{rid}.png"
            image_path = str(image_file.resolve())
            counts["images"] += 1
            recipe = recipe_from_json(rec, image_path=image_path).model_copy(
                update={"image_description": None}
            )
            if data.add_recipe(recipe):
                counts["recipes"] += 1

    reviews_path = RAW_DIR / "user-reviews.json"
    if not reviews_path.is_file():
        reviews_path = RAW_DIR / "Synthetic-User-Reviews.json"
    if reviews_path.is_file():
        reviews = _load_json(reviews_path)
        for rec in reviews:
            if data.add_review(review_from_json(rec)):
                counts["reviews"] += 1

    return counts


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Import raw recipes, reviews, and images into processed JSON"
    )
    parser.parse_args()
    counts = import_all()
    print(counts)


if __name__ == "__main__":
    main()