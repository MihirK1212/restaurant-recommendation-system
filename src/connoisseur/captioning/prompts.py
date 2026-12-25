from __future__ import annotations


def recipe_caption_prompt(food_name: str) -> tuple[str, str]:
    system = (
        "Describe food images accurately. Focus on visible ingredients, colors, "
        "textures, and presentation. Do not invent invisible details."
    )
    user = (
        f"This image shows {food_name}. Return a concise caption only."
    )
    return system, user