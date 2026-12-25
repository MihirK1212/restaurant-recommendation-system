from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Restaurant(BaseModel):
    item_id: int
    name: str
    location: str
    cuisine: str
    type: str
    rating: float | None = None
    price_range: int | None = None
    signatures: list[str] = Field(default_factory=list)
    vibes: list[str] = Field(default_factory=list)
    description: str = ""
    shortcomings: list[str] = Field(default_factory=list)
    source_paragraph: str | None = None

    @property
    def doc_id(self) -> str:
        return f"rest_{self.item_id}"


class Recipe(BaseModel):
    id: int
    name: str
    cuisine: str
    servings: int | None = None
    prep_time: str = ""
    cook_time: str = ""
    total_time: str = ""
    ingredients: list[str] = Field(default_factory=list)
    directions: list[str] = Field(default_factory=list)
    image_description: str | None = None
    image_path: str | None = None

    @property
    def doc_id(self) -> str:
        return f"recipe_{self.id}"

    @property
    def image_doc_id(self) -> str:
        return f"recipe_image_{self.id}"


class Review(BaseModel):
    review_id: int
    item_id: int
    user_id: str = ""
    title: str = ""
    text: str
    rating: float | None = None
    date: str = ""
    image_captions: list[str] = Field(default_factory=list)

    @property
    def doc_id(self) -> str:
        return f"review_{self.review_id}"


class ImageAsset(BaseModel):
    id: str
    entity_type: Literal["recipe"]
    entity_id: int
    path: str