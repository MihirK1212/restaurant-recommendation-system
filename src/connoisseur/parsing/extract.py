from __future__ import annotations

from pydantic import BaseModel, Field, ValidationError

from connoisseur.config import RESTAURANT_ITEM_ID_BASE
from connoisseur.llm import get_llm
from connoisseur.parsing.prompts import build_extraction_prompt, build_repair_prompt
from connoisseur.pipelines.normalize import restaurant_from_structured
from connoisseur.schemas.entities import Restaurant


class ExtractedRestaurant(BaseModel):
    name: str
    location: str
    type: str
    cuisine: str
    rating: float | None = None
    price_range: int | None = None
    signatures: list[str] = Field(default_factory=list)
    vibes: list[str] = Field(default_factory=list)
    description: str = ""
    shortcomings: list[str] = Field(default_factory=list)


def extract_restaurant_from_paragraph(
    paragraph: str,
    item_id: int,
) -> Restaurant:
    llm = get_llm()
    system, user = build_extraction_prompt(paragraph)
    raw = llm.complete(
        [{"role": "system", "content": system}, {"role": "user", "content": user}]
    )
    data = None
    attempts = 0
    current = raw
    while data is None and attempts < 4:
        attempts += 1
        try:
            parsed = ExtractedRestaurant.model_validate_json(current.strip().removeprefix("```json").removesuffix("```"))
            data = parsed
        except ValidationError as e:
            rs, ru = build_repair_prompt(current, str(e))
            current = llm.complete(
                [{"role": "system", "content": rs}, {"role": "user", "content": ru}]
            )

    if data is None:
        raise RuntimeError(f"Failed to parse restaurant at item_id {item_id}")

    payload = data.model_dump()
    payload["itemId"] = item_id
    restaurant = restaurant_from_structured(payload, item_id=item_id)
    restaurant.source_paragraph = paragraph
    return restaurant


def item_id_for_seq(seq: int) -> int:
    return RESTAURANT_ITEM_ID_BASE + seq