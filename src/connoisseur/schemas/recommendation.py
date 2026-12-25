from __future__ import annotations

from pydantic import BaseModel, Field


class UserProfile(BaseModel):
    favorite_cuisines: list[str] = Field(default_factory=list)
    dietary_restrictions: list[str] = Field(default_factory=list)
    dining_occasions: list[str] = Field(default_factory=list)
    price_range: str = ""
    adventurousness_score: int = 5
    flavor_preferences: list[str] = Field(default_factory=list)
    summary: str = ""


class RecommendationItem(BaseModel):
    id: str
    name: str
    kind: str
    reasoning: str


class RecommendationResult(BaseModel):
    restaurants: list[RecommendationItem] = Field(default_factory=list)
    recipes: list[RecommendationItem] = Field(default_factory=list)