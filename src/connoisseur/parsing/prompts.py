from __future__ import annotations

EXAMPLE_OUTPUT = """{
        "name": "Mar de Cortez",
        "location": "Santa Monica",
        "type": "casual taqueria",
        "cuisine": "Baja-style seafood",
        "rating": 4.2,
        "price_range": 1,
        "signatures": ["beer-battered snapper tacos", "zesty octopus ceviche"],
        "vibes": ["salt-air energy"],
        "description": "Open-air dining near the pier with coastal seafood.",
        "shortcomings": []
        }"""


def build_extraction_prompt(paragraph: str) -> tuple[str, str]:
    system = """You extract restaurant data from unstructured text into JSON.
            Return only a valid JSON object.
            Use null for missing scalars and [] for missing lists.
            price_range is the count of $ symbols ($=1, $$=2, etc).
            rating is numeric out of 5.
            Do not invent facts not present in the text."""
    user = f"""Convert this restaurant description to JSON with keys:
            name, location, type, cuisine, rating, price_range, signatures (list),
            vibes (list), description, shortcomings (list).

            Example output shape:
            {EXAMPLE_OUTPUT}

            Description:
            {paragraph}"""
    return system, user


def build_repair_prompt(candidate: str, error: str) -> tuple[str, str]:
    system = "Return only corrected valid JSON. No markdown."
    user = f"""Fix JSON syntax using the error.

            Candidate:
            {candidate}

            Error:
            {error}"""
    return system, user