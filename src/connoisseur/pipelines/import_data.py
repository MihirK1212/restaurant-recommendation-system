from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from connoisseur.config import RAW_DIR, RECIPE_IMAGES_DIR, ensure_dirs
from connoisseur.pipelines.normalize import (
    recipe_from_json,
    restaurant_from_structured,
    review_from_json,
    split_culinary_map,
)
from connoisseur.stores.data import DataStore


def _load_json(path: Path) -> list | dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def import_all(store: DataStore | None = None) -> dict[str, int]:
    ensure_dirs()
    data = store or DataStore()
    counts = {"restaurants": 0, "recipes": 0, "reviews": 0, "images": 0}

    map_path = RAW_DIR / "California-Culinary-Map.txt"
    if map_path.is_file():
        text = map_path.read_text(encoding="utf-8")
        paragraphs = split_culinary_map(text)
        data.save_culinary_map(paragraphs)

    structured_path = RAW_DIR / "structured-restaurants.json"
    if not structured_path.is_file():
        structured_path = RAW_DIR / "structured_restaurant_data.json"
    if structured_path.is_file():
        records = _load_json(structured_path)
        if isinstance(records, dict):
            records = [records]
        for i, rec in enumerate(records):
            restaurant = restaurant_from_structured(rec)
            if restaurant.item_id <= 0:
                restaurant = restaurant.model_copy(
                    update={"item_id": 1_000_001 + i}
                )
            if data.add_restaurant(restaurant):
                counts["restaurants"] += 1

    recipes_path = RAW_DIR / "Recipes.json"
    if recipes_path.is_file():
        recipes = _load_json(recipes_path)
        raw_img_dir = RAW_DIR / "recipe_images"
        for rec in recipes:
            rid = int(rec["id"])
            if data.get_recipe(rid):
                continue
            dest = RECIPE_IMAGES_DIR / f"recipe{rid}.png"
            src_candidates = [
                raw_img_dir / f"recipe{rid}.png",
                raw_img_dir / f"recipe_{rid}.png",
                raw_img_dir / "synthetic_recipe_images" / f"recipe{rid}.png",
            ]
            image_path = None
            for src in src_candidates:
                if src.is_file():
                    shutil.copy2(src, dest)
                    image_path = str(dest)
                    counts["images"] += 1
                    break
            recipe = recipe_from_json(rec, image_path=image_path)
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

    augmented_reviews = RAW_DIR / "augmented-user-review.json"
    if augmented_reviews.is_file():
        reviews = _load_json(augmented_reviews)
        for i, rec in enumerate(reviews):
            name = rec.get("restaurant_name", "")
            restaurant_matches = data.find_restaurants_by_name(name)
            item_id = (
                restaurant_matches[0].item_id if restaurant_matches else 1_000_001 + i
            )
            review = review_from_json(
                {
                    "reviewId": 9_000_000 + i,
                    "itemId": item_id,
                    "text": rec.get("review_text", ""),
                    "rating": rec.get("rating"),
                    "date": rec.get("visit_date", ""),
                    "image_captions": [rec.get("image_description")]
                    if rec.get("image_description")
                    else [],
                }
            )
            if data.add_review(review):
                counts["reviews"] += 1

    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Import raw data into processed JSON")
    parser.parse_args()
    counts = import_all()
    print(counts)


if __name__ == "__main__":
    main()