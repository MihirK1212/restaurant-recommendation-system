from __future__ import annotations

from pathlib import Path
from typing import Any

import chromadb
from chromadb.config import Settings

from connoisseur.config import CHROMA_DIR
from connoisseur.rag import documents as docfn
from connoisseur.rag.embed import embed_clip_text, embed_images, embed_texts
from connoisseur.schemas.entities import Recipe, Restaurant, Review
from connoisseur.stores.data import DataStore

COL_RESTAURANTS = "restaurants"
COL_RECIPES_TEXT = "recipes_text"
COL_RECIPES_IMAGE = "recipes_image"
COL_REVIEWS = "reviews"


class VectorIndex:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or CHROMA_DIR
        self.path.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(
            path=str(self.path),
            settings=Settings(anonymized_telemetry=False),
        )

    def _col(self, name: str):
        return self.client.get_or_create_collection(name=name, metadata={"hnsw:space": "cosine"})

    def rebuild_all(self, store: DataStore) -> None:
        for collection in (
            COL_RESTAURANTS,
            COL_RECIPES_TEXT,
            COL_RECIPES_IMAGE,
            COL_REVIEWS,
        ):
            try:
                self.client.delete_collection(collection)
            except Exception:
                pass
        self.add_documents(
            restaurants=store.list_restaurants(),
            recipes=store.list_recipes(),
            reviews=store.list_reviews(),
        )

    def add_documents(
        self,
        restaurants: list[Restaurant] | None = None,
        recipes: list[Recipe] | None = None,
        reviews: list[Review] | None = None,
    ) -> None:
        restaurants = restaurants or []
        recipes = recipes or []
        reviews = reviews or []

        rest_ids, rest_docs, rest_meta, rest_emb = [], [], [], []
        for r in restaurants:
            text, meta = docfn.restaurant_document(r)
            rest_ids.append(r.doc_id)
            rest_docs.append(text)
            rest_meta.append(meta)
        if rest_docs:
            rest_emb = embed_texts(rest_docs).tolist()
        self._add(COL_RESTAURANTS, rest_ids, rest_docs, rest_meta, rest_emb)

        rt_ids, rt_docs, rt_meta, rt_emb = [], [], [], []
        for rec in recipes:
            text, meta = docfn.recipe_text_document(rec)
            rt_ids.append(rec.doc_id)
            rt_docs.append(text)
            rt_meta.append(meta)
        if rt_docs:
            rt_emb = embed_texts(rt_docs).tolist()
        self._add(COL_RECIPES_TEXT, rt_ids, rt_docs, rt_meta, rt_emb)

        ri_ids, ri_docs, ri_meta, ri_paths = [], [], [], []
        for rec in recipes:
            pair = docfn.recipe_image_document(rec)
            if not pair:
                continue
            text, meta = pair
            ri_ids.append(rec.image_doc_id)
            ri_docs.append(text)
            ri_meta.append(meta)
            ri_paths.append(rec.image_path)
        if ri_paths:
            ri_emb = embed_images(ri_paths).tolist()
            self._add(COL_RECIPES_IMAGE, ri_ids, ri_docs, ri_meta, ri_emb)

        rv_ids, rv_docs, rv_meta, rv_emb = [], [], [], []
        for rev in reviews:
            text, meta = docfn.review_document(rev)
            rv_ids.append(rev.doc_id)
            rv_docs.append(text)
            rv_meta.append(meta)
        if rv_docs:
            rv_emb = embed_texts(rv_docs).tolist()
        self._add(COL_REVIEWS, rv_ids, rv_docs, rv_meta, rv_emb)

    def _add(
        self,
        collection: str,
        ids: list[str],
        documents: list[str],
        metadatas: list[dict[str, Any]],
        embeddings: list[list[float]],
    ) -> None:
        if not ids:
            return
        col = self._col(collection)
        col.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings,
        )

    def query_text(
        self,
        collection: str,
        query: str,
        k: int = 10,
        where: dict | None = None,
    ) -> list[tuple[str, str, dict, float]]:
        col = self._col(collection)
        if col.count() == 0:
            return []
        q = embed_texts([query])[0].tolist()
        res = col.query(
            query_embeddings=[q],
            n_results=min(k, col.count()),
            where=where,
            include=["documents", "metadatas", "distances"],
        )
        return self._unwrap(res)

    def query_clip_text(
        self,
        collection: str,
        query: str,
        k: int = 10,
        where: dict | None = None,
    ) -> list[tuple[str, str, dict, float]]:
        col = self._col(collection)
        if col.count() == 0:
            return []
        q = embed_clip_text([query])[0].tolist()
        res = col.query(
            query_embeddings=[q],
            n_results=min(k, col.count()),
            where=where,
            include=["documents", "metadatas", "distances"],
        )
        return self._unwrap(res)

    @staticmethod
    def _unwrap(res: dict) -> list[tuple[str, str, dict, float]]:
        ids = res["ids"][0]
        docs = res["documents"][0]
        metas = res["metadatas"][0]
        dists = res["distances"][0]
        out = []
        for i, d, m, dist in zip(ids, docs, metas, dists):
            sim = 1.0 - float(dist)
            out.append((i, d or "", m or {}, sim))
        return out