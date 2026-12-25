from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel


class RetrievedHit(BaseModel):
    id: str
    entity_type: Literal["restaurant", "recipe"]
    score: float
    snippet: str
    metadata: dict[str, Any] = {}