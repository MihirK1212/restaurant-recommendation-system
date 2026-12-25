from __future__ import annotations

import re
from typing import Any

from connoisseur.config import RESTAURANT_ITEM_ID_BASE
from connoisseur.schemas.entities import Recipe, Restaurant, Review


def price_range_to_int(value: Any) -> int | None:
    if value is None:
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        dollars = value.count("$")
        if dollars > 0:
            return dollars
    return None


def signatures_from_record(data: dict[str, Any]) -> list[str]:
    if "signatures" in data and isinstance(data["signatures"], list):
        return [str(s) for s in data["signatures"]]
    if "signature_dish" in data and data["signature_dish"]:
        return [str(data["signature_dish"])]
    return []


def vibes_from_record(data: dict[str, Any]) -> list[str]:
    if "vibes" in data and isinstance(data["vibes"], list):
        return [str(v) for v in data["vibes"]]
    if data.get("vibe"):
        return [str(data["vibe"])]
    return []


def restaurant_from_structured(data: dict[str, Any], item_id: int | None = None) -> Restaurant:
    iid = int(data.get("itemId") or data.get("item_id") or item_id or 0)
    location = str(
        data.get("location") or data.get("neighborhood") or ""
    ).strip()
    cuisine = str(data.get("cuisine") or data.get("food_style") or "").strip()
    env = str(data.get("environment") or data.get("description") or "")
    shortcomings = data.get("shortcomings") or []
    if not isinstance(shortcomings, list):
        shortcomings = []
    return Restaurant(
        item_id=iid,
        name=str(data.get("name", "")).strip(),
        location=location,
        cuisine=cuisine,
        type=str(data.get("type", "")).strip(),
        rating=float(data["rating"]) if data.get("rating") is not None else None,
        price_range=price_range_to_int(data.get("price_range")),
        signatures=signatures_from_record(data),
        vibes=vibes_from_record(data),
        description=env.strip(),
        shortcomings=[str(s) for s in shortcomings],
    )


def split_culinary_map(text: str) -> list[str]:
    parts = [p.strip() for p in text.split("\n\n") if p.strip()]
    if parts and parts[0].startswith("###"):
        return parts[1:]
    return parts


def recipe_from_json(data: dict[str, Any], image_path: str | None = None) -> Recipe:
    return Recipe(
        id=int(data["id"]),
        name=str(data.get("name", "")),
        cuisine=str(data.get("cuisine", "")),
        servings=int(data["servings"]) if data.get("servings") else None,
        prep_time=str(data.get("prep_time", "")),
        cook_time=str(data.get("cook_time", "")),
        total_time=str(data.get("total_time", "")),
        ingredients=[str(i) for i in data.get("ingredients", [])],
        directions=[str(d) for d in data.get("directions", [])],
        image_description=data.get("image_description"),
        image_path=image_path,
    )


def review_from_json(data: dict[str, Any]) -> Review:
    import ast

    captions = data.get("image_captions") or []
    if isinstance(captions, str):
        captions = []
    return Review(
        review_id=int(data.get("reviewId") or data.get("review_id")),
        item_id=int(data.get("itemId") or data.get("item_id")),
        user_id=str(data.get("userId") or data.get("user_id") or ""),
        title=str(data.get("title", "")),
        text=str(data.get("text", "")),
        rating=float(data["rating"]) if data.get("rating") is not None else None,
        date=str(data.get("date", "")),
        image_captions=[str(c) for c in captions],
    )


def assign_item_ids_from_map_order(paragraphs: list[str]) -> dict[str, int]:
    name_re = re.compile(r"\*\*([^*]+)\*\*")
    mapping: dict[str, int] = {}
    for i, para in enumerate(paragraphs):
        m = name_re.search(para)
        if m:
            mapping[m.group(1).strip()] = RESTAURANT_ITEM_ID_BASE + i
    return mapping