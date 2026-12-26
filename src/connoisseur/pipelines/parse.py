from __future__ import annotations

from connoisseur.config import RAW_DIR, RESTAURANT_ITEM_ID_BASE
from connoisseur.parsing.extract import extract_restaurant_from_paragraph
from connoisseur.stores.data import DataStore
from connoisseur.utils import split_culinary_map


def run_parse(store: DataStore | None = None) -> int:
    data = store or DataStore()
    map_path = RAW_DIR / "California-Culinary-Map.txt"
    if not map_path.is_file():
        return 0

    paragraphs = split_culinary_map(map_path.read_text(encoding="utf-8"))
    count = 0
    for index, paragraph in enumerate(paragraphs):
        item_id = RESTAURANT_ITEM_ID_BASE + index
        if data.get_restaurant(item_id):
            continue
        restaurant = extract_restaurant_from_paragraph(paragraph, item_id)
        if data.add_restaurant(restaurant):
            count += 1
    return count


def main() -> None:
    print(run_parse())


if __name__ == "__main__":
    main()