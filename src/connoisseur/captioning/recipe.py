from __future__ import annotations

from pathlib import Path

from connoisseur.captioning.prompts import recipe_caption_prompt
from connoisseur.llm import get_llm
from connoisseur.stores.data import DataStore


def caption_recipe_images(store: DataStore | None = None) -> int:
    data = store or DataStore()
    llm = get_llm()
    updated = 0
    for recipe in data.list_recipes():
        if recipe.image_description or not recipe.image_path:
            continue
        path = Path(recipe.image_path)
        if not path.is_file():
            continue
        system, user = recipe_caption_prompt(recipe.name)
        caption = llm.caption_image(system, user, path)
        if data.set_recipe_caption(recipe.id, caption):
            updated += 1
    return updated