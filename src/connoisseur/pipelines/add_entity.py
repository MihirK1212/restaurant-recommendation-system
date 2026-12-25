from __future__ import annotations

import argparse
import json
from pathlib import Path

from connoisseur.parsing.extract import extract_restaurant_from_paragraph
from connoisseur.pipelines.normalize import (
    recipe_from_json,
    restaurant_from_structured,
    review_from_json,
)
from connoisseur.rag.index import VectorIndex
from connoisseur.stores.data import DataStore


def _read_input(path: str | None) -> str:
    if path:
        return Path(path).read_text(encoding="utf-8")
    return input("Entity data: ").strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="Add one new entity and index it")
    parser.add_argument("entity_type", choices=["restaurant", "recipe", "review"])
    parser.add_argument("--file")
    parser.add_argument("--id", type=int, help="Required for a restaurant paragraph")
    args = parser.parse_args()

    raw = _read_input(args.file)
    data_store = DataStore()
    index = VectorIndex()

    if args.entity_type == "restaurant":
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            if args.id is None:
                parser.error("--id is required for a restaurant paragraph")
            entity = extract_restaurant_from_paragraph(raw, args.id)
        else:
            entity = restaurant_from_structured(data, item_id=args.id)
            if entity.item_id <= 0:
                parser.error("restaurant JSON must include item_id/itemId or use --id")
        if not data_store.add_restaurant(entity):
            raise SystemExit(f"Restaurant {entity.item_id} already exists")
        index.add_documents(restaurants=[entity])
    elif args.entity_type == "recipe":
        entity = recipe_from_json(json.loads(raw))
        if not data_store.add_recipe(entity):
            raise SystemExit(f"Recipe {entity.id} already exists")
        index.add_documents(recipes=[entity])
    else:
        entity = review_from_json(json.loads(raw))
        if not data_store.add_review(entity):
            raise SystemExit(f"Review {entity.review_id} already exists")
        index.add_documents(reviews=[entity])

    print(entity.doc_id)


if __name__ == "__main__":
    main()
