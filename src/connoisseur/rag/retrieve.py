from __future__ import annotations

from connoisseur.rag.index import VectorIndex
from connoisseur.schemas.rag import RetrievedHit


def _minmax(scores: list[float]) -> list[float]:
    if not scores:
        return []
    lo, hi = min(scores), max(scores)
    if hi - lo < 1e-9:
        return [1.0] * len(scores)
    return [(s - lo) / (hi - lo) for s in scores]


def _rrf(ranks: list[int], k: int = 60) -> float:
    return sum(1.0 / (k + r) for r in ranks)


class Retriever:
    def __init__(self, index: VectorIndex | None = None) -> None:
        self.index = index or VectorIndex()

    def retrieve_restaurants(
        self, query: str, k: int = 15, where: dict | None = None
    ) -> list[RetrievedHit]:
        rows = self.index.query_text(
            "restaurants", query, k=k, where=where
        )
        return [
            RetrievedHit(
                id=meta.get("doc_id", doc_id),
                entity_type="restaurant",
                score=score,
                snippet=(doc or "").replace("\n", " ")[:200],
                metadata=meta,
            )
            for doc_id, doc, meta, score in rows
        ]

    def retrieve_recipes_fused(
        self, query: str, k_text: int = 15, k_img: int = 15, top_n: int = 15
    ) -> list[RetrievedHit]:
        text_rows = self.index.query_text("recipes_text", query, k=k_text)
        img_rows = self.index.query_clip_text("recipes_image", query, k=k_img)

        entity_ranks: dict[str, list[tuple[int, str, dict, float]]] = {}

        for rank, (_, doc, meta, score) in enumerate(text_rows, start=1):
            rid = str(meta.get("recipe_id") or meta.get("entity_id"))
            entity_ranks.setdefault(rid, []).append((rank, doc, meta, score))

        for rank, (_, doc, meta, score) in enumerate(img_rows, start=1):
            rid = str(meta.get("recipe_id") or meta.get("entity_id"))
            entity_ranks.setdefault(rid, []).append((rank, doc, meta, score))

        fused: list[tuple[str, float, str, dict]] = []
        for rid, entries in entity_ranks.items():
            ranks = [e[0] for e in entries]
            score = _rrf(ranks)
            best = max(entries, key=lambda e: e[3])
            _, doc, meta, _ = best
            doc_id = meta.get("doc_id", f"recipe_{rid}")
            fused.append((str(doc_id), score, doc, meta))

        fused.sort(key=lambda x: x[1], reverse=True)
        return [
            RetrievedHit(
                id=doc_id,
                entity_type="recipe",
                score=score,
                snippet=(snippet or "").replace("\n", " ")[:200],
                metadata=meta,
            )
            for doc_id, score, snippet, meta in fused[:top_n]
        ]

    def retrieve_for_recommendation(
        self, query: str, k_restaurants: int = 12, k_recipes: int = 12
    ) -> list[RetrievedHit]:
        restaurants = self.retrieve_restaurants(query, k=k_restaurants)
        recipes = self.retrieve_recipes_fused(query, top_n=k_recipes)
        return restaurants + recipes

    @staticmethod
    def format_hits(hits: list[RetrievedHit], max_items: int = 20) -> str:
        lines = []
        for h in hits[:max_items]:
            lines.append(
                f"- id={h.id} type={h.entity_type} score={h.score:.3f} {h.snippet}"
            )
        return "\n".join(lines)