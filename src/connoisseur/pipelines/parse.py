from __future__ import annotations

from connoisseur.parsing.extract import extract_restaurant_from_paragraph
from connoisseur.stores.data import DataStore


def run_parse(store: DataStore | None = None) -> int:
    data = store or DataStore()
    count = 0
    for record in data.list_culinary_map():
        item_id = int(record["item_id"])
        if data.get_restaurant(item_id):
            continue
        restaurant = extract_restaurant_from_paragraph(
            str(record["paragraph"]), item_id
        )
        if data.add_restaurant(restaurant):
            count += 1
    return count


def main() -> None:
    print(run_parse())


if __name__ == "__main__":
    main()