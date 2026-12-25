from connoisseur.config import RESTAURANT_ITEM_ID_BASE
from connoisseur.pipelines.normalize import (
    restaurant_from_structured,
    recipe_from_json,
    split_culinary_map,
)


def test_restaurant_schema_merge():
    r = restaurant_from_structured(
        {
            "name": "Iron & Embers",
            "neighborhood": "DTLA",
            "cuisine": "Steakhouse",
            "type": "fine dining",
            "rating": 4.8,
            "price_range": "$$$$",
            "signature_dish": "ribeye",
            "vibes": ["moody"],
            "description": "Smoky room",
        },
        item_id=RESTAURANT_ITEM_ID_BASE,
    )
    assert r.doc_id == f"rest_{RESTAURANT_ITEM_ID_BASE}"
    assert r.location == "DTLA"
    assert r.price_range == 4
    assert r.signatures == ["ribeye"]


def test_recipe_image_doc_id():
    rec = recipe_from_json({"id": 7, "name": "Test", "cuisine": "X"}, image_path="/a.png")
    assert rec.image_doc_id == "recipe_image_7"


def test_split_map_skips_header():
    text = "### Title\n\nPara one\n\nPara two"
    parts = split_culinary_map(text)
    assert parts[0].startswith("Para one")