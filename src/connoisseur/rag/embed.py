from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from sentence_transformers import SentenceTransformer
from transformers import CLIPModel, CLIPProcessor

from connoisseur.config import EMBEDDING_CLIP_MODEL, EMBEDDING_TEXT_MODEL


@lru_cache(maxsize=1)
def text_model() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_TEXT_MODEL)


@lru_cache(maxsize=1)
def clip_bundle() -> tuple[CLIPModel, CLIPProcessor, str]:
    device = "cpu"
    model = CLIPModel.from_pretrained(EMBEDDING_CLIP_MODEL).to(device)
    processor = CLIPProcessor.from_pretrained(EMBEDDING_CLIP_MODEL, use_fast=True)
    model.eval()
    return model, processor, device


def embed_texts(texts: list[str], batch_size: int = 64) -> np.ndarray:
    return text_model().encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=False,
        normalize_embeddings=True,
    ).astype(np.float32)


def _l2_normalize(feats: torch.Tensor) -> torch.Tensor:
    return feats / feats.norm(dim=-1, keepdim=True)


@torch.no_grad()
def embed_images(paths: list[str | Path], batch_size: int = 16) -> np.ndarray:
    model, processor, device = clip_bundle()
    vecs = []
    for i in range(0, len(paths), batch_size):
        batch = paths[i : i + batch_size]
        imgs = [Image.open(p).convert("RGB") for p in batch]
        inputs = processor(images=imgs, return_tensors="pt").to(device)
        vision_outputs = model.vision_model(pixel_values=inputs["pixel_values"])
        feats = model.visual_projection(vision_outputs.pooler_output)
        feats = _l2_normalize(feats)
        vecs.append(feats.cpu().numpy().astype(np.float32))
    return np.vstack(vecs) if vecs else np.zeros((0, 512), dtype=np.float32)


@torch.no_grad()
def embed_clip_text(queries: list[str]) -> np.ndarray:
    model, processor, device = clip_bundle()
    inputs = processor(text=queries, return_tensors="pt", padding=True).to(device)
    text_outputs = model.text_model(
        input_ids=inputs["input_ids"],
        attention_mask=inputs.get("attention_mask"),
    )
    feats = model.text_projection(text_outputs.pooler_output)
    feats = _l2_normalize(feats)
    return feats.cpu().numpy().astype(np.float32)