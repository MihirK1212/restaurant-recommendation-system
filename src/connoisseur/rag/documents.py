from __future__ import annotations

from connoisseur.schemas.entities import Recipe, Restaurant, Review


def restaurant_document(r: Restaurant) -> tuple[str, dict]:
    sig = ", ".join(r.signatures) if r.signatures else ""
    vibes = ", ".join(r.vibes) if r.vibes else ""
    text = (
        f"Restaurant: {r.name}\n"
        f"Cuisine: {r.cuisine}\n"
        f"Location: {r.location}\n"
        f"Type: {r.type}\n"
        f"Vibes: {vibes}\n"
        f"Signatures: {sig}\n"
        f"Description: {r.description}"
    ).strip()
    meta = {
        "doc_id": r.doc_id,
        "entity_type": "restaurant",
        "entity_id": str(r.item_id),
        "cuisine": r.cuisine,
        "location": r.location,
        "name": r.name,
    }
    return text, meta


def recipe_text_document(rec: Recipe) -> tuple[str, dict]:
    ingredients = ", ".join(rec.ingredients[:12])
    cap = rec.image_description or ""
    text = (
        f"Recipe: {rec.name}\n"
        f"Cuisine: {rec.cuisine}\n"
        f"Ingredients: {ingredients}\n"
        f"Caption: {cap}"
    ).strip()
    meta = {
        "doc_id": rec.doc_id,
        "entity_type": "recipe",
        "entity_id": str(rec.id),
        "recipe_id": str(rec.id),
        "cuisine": rec.cuisine,
        "name": rec.name,
        "modality": "text",
    }
    return text, meta


def recipe_image_document(rec: Recipe) -> tuple[str, dict] | None:
    if not rec.image_path:
        return None
    text = rec.name
    meta = {
        "doc_id": rec.image_doc_id,
        "entity_type": "recipe",
        "entity_id": str(rec.id),
        "recipe_id": str(rec.id),
        "cuisine": rec.cuisine,
        "name": rec.name,
        "image_path": rec.image_path,
        "modality": "image",
    }
    return text, meta


def review_document(rev: Review) -> tuple[str, dict]:
    caps = " ".join(rev.image_captions)
    text = f"Review: {rev.title}\n{rev.text}\nCaptions: {caps}".strip()
    meta = {
        "doc_id": rev.doc_id,
        "entity_type": "review",
        "entity_id": str(rev.review_id),
        "item_id": str(rev.item_id),
    }
    return text, meta