import json
import tempfile
from pathlib import Path

from connoisseur.pipelines import import_data
from connoisseur.pipelines.import_data import import_all
from connoisseur.stores.data import DataStore


def test_import_writes_processed_json_and_skips_existing_ids(monkeypatch):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        raw = root / "raw"
        processed = root / "processed"
        images = root / "assets" / "recipe_images"
        raw.mkdir(parents=True)
        images.mkdir(parents=True)

        monkeypatch.setattr(import_data, "RAW_DIR", raw)
        monkeypatch.setattr(import_data, "RECIPE_IMAGES_DIR", images)

        (raw / "Recipes.json").write_text(
            json.dumps(
                [
                    {
                        "id": 3,
                        "name": "Soup",
                        "cuisine": "French",
                        "ingredients": [],
                        "directions": [],
                    }
                ]
            ),
            encoding="utf-8",
        )
        raw_images = raw / "recipe_images"
        raw_images.mkdir()
        (raw_images / "recipe3.png").write_bytes(b"png")

        store = DataStore(processed)
        first = import_all(store)
        second = import_all(store)

        assert first["recipes"] == 1
        assert second["recipes"] == 0
        assert json.loads((processed / "recipes.json").read_text())[0]["id"] == 3
        recipe = store.list_recipes()[0]
        assert Path(recipe.image_path).name == "recipe3.png"
