import json

from connoisseur.pipelines import parse
from connoisseur.schemas.entities import Restaurant
from connoisseur.stores.data import DataStore


def test_parse_skips_existing_restaurant_id(tmp_path, monkeypatch):
    store = DataStore(tmp_path)
    store.add_restaurant(
        Restaurant(
            item_id=1_000_001,
            name="Existing",
            location="Los Angeles",
            cuisine="Californian",
            type="restaurant",
        )
    )
    (tmp_path / "culinary-map.json").write_text(
        json.dumps([{"item_id": 1_000_001, "paragraph": "Raw text"}]),
        encoding="utf-8",
    )

    def fail_if_called(*args, **kwargs):
        raise AssertionError("existing entity should not be parsed again")

    monkeypatch.setattr(parse, "extract_restaurant_from_paragraph", fail_if_called)
    assert parse.run_parse(store) == 0
