from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = Path(os.environ.get("DATA_DIR", ROOT / "data")).resolve()
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
ASSETS_DIR = DATA_DIR / "assets"
RECIPE_IMAGES_DIR = ASSETS_DIR / "recipe_images"

STORAGE_DIR = Path(os.environ.get("STORAGE_DIR", ROOT / "storage")).resolve()
CHROMA_DIR = STORAGE_DIR / "chroma"

LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "openai").lower()

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_VISION_MODEL = os.environ.get("OPENAI_VISION_MODEL", OPENAI_MODEL)

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")

WATSONX_API_KEY = os.environ.get("WATSONX_API_KEY", "")
WATSONX_URL = os.environ.get("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
WATSONX_PROJECT_ID = os.environ.get("WATSONX_PROJECT_ID", "")
WATSONX_MODEL = os.environ.get("WATSONX_MODEL", "ibm/granite-4-h-small")

EMBEDDING_TEXT_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_CLIP_MODEL = "openai/clip-vit-base-patch32"

RESTAURANT_ITEM_ID_BASE = 1_000_001


def ensure_dirs() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    RECIPE_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)