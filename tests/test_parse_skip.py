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
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "California-Culinary-Map.txt").write_text(
        "First paragraph.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(parse, "RAW_DIR", raw)

    def fail_if_called(*args, **kwargs):
        raise AssertionError("existing entity should not be parsed again")

    monkeypatch.setattr(parse, "extract_restaurant_from_paragraph", fail_if_called)
    assert parse.run_parse(store) == 0


def test_parse_splits_raw_map_into_restaurants(tmp_path, monkeypatch):
    raw = tmp_path / "raw"
    processed = tmp_path / "processed"
    raw.mkdir()
    (raw / "California-Culinary-Map.txt").write_text(
        "### Header\n\nFirst restaurant paragraph.\n\nSecond restaurant paragraph.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(parse, "RAW_DIR", raw)

    def fake_extract(paragraph: str, item_id: int):
        return Restaurant(
            item_id=item_id,
            name=f"Place {item_id}",
            location="Los Angeles",
            cuisine="Californian",
            type="restaurant",
            source_paragraph=paragraph,
        )

    monkeypatch.setattr(parse, "extract_restaurant_from_paragraph", fake_extract)
    store = DataStore(processed)
    assert parse.run_parse(store) == 2

    restaurants = store.list_restaurants()
    assert [r.item_id for r in restaurants] == [1_000_001, 1_000_002]
    assert restaurants[0].source_paragraph == "First restaurant paragraph."
    assert restaurants[1].name == "Place 1000002"