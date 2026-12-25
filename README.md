# Connoisseur

Multimodal restaurant and recipe recommendation application with LangGraph recommendations, multimodal RAG, and MCP-backed Ask chat.

`Course Assignments/` is reference material only. **Application code never reads that folder.**

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
copy .env.example .env
```

Set `OPENAI_API_KEY` in `.env` (default provider: OpenAI).

Optional extras: `pip install -e ".[anthropic]"` or `pip install -e ".[watsonx]"`.

## Data (`data/raw/`)

Place files yourself (no automatic download):

| File | Purpose |
|------|---------|
| `California-Culinary-Map.txt` | Raw restaurant paragraphs |
| `Recipes.json` | Recipe catalog (`id`, `name`, `cuisine`, …) |
| `user-reviews.json` | Reviews (`reviewId`, `itemId`, `text`, …) |
| `recipe_images/recipe{id}.png` | One image per recipe id |

Optional:

- `structured-restaurants.json` or `structured_restaurant_data.json` — skip LLM parsing for those rows
- `augmented-user-review.json` — narrative reviews keyed by restaurant name

Public dataset URLs are listed in course notebooks if you need sources.

## Pipelines

```bash
connoisseur-import
connoisseur-parse    # parse only restaurant IDs missing from processed JSON
connoisseur-caption  # caption only recipes without image_description
connoisseur-reindex  # rebuild Chroma from all processed JSON
```

Processed records are stored in `data/processed/restaurants.json`,
`recipes.json`, and `reviews.json`. Import, parsing, and captioning skip
entities whose IDs or generated fields already exist.

Add one new entity to processed JSON and the index:

```bash
connoisseur-add restaurant --id 1000200 --file new-restaurant.txt
connoisseur-add recipe --file new-recipe.json
connoisseur-add review --file new-review.json
```

Existing IDs cannot be replaced. Run `connoisseur-reindex` whenever a clean
full index is preferable.

## Run UI

```bash
connoisseur-serve
```

- **Recommend** — LangGraph workflow with real RAG retrieval
- **Ask** — MCP tools + OpenAI tool calling (stdio MCP server)

MCP server alone: `python -m connoisseur.mcp.server`

## Layout

```
src/connoisseur/
  config.py      paths and env
  llm/           provider-agnostic LLM access
  stores/        processed JSON access
  rag/           embeddings, Chroma, retrieval
  agents/        LangGraph recommendation
  services/      shared lookup/search
  mcp/           server + Ask client
  pipelines/     import, parse, caption, reindex
  app/           Gradio UI
data/raw/         your inputs (gitignored contents)
data/processed/   canonical JSON datasets
storage/          Chroma index (gitignored)
```