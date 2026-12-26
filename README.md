# Connoisseur

Multimodal restaurant and recipe recommendation application with LangGraph recommendations, multimodal RAG, and MCP-backed Ask chat.

`Course Assignments/` is reference material only. **Application code never reads that folder.**

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev,anthropic]"
copy .env.example .env
```

Set `ANTHROPIC_API_KEY` in `.env` (default provider: Anthropic). Override with `LLM_PROVIDER` if needed.

Other providers: set `LLM_PROVIDER=openai` or `watsonx` and the matching API keys. For Watsonx: `pip install -e ".[watsonx]"`.

## Data (`data/raw/`)

Place source files yourself (no automatic download). Only original inputs belong here:

| File | Purpose |
|------|---------|
| `California-Culinary-Map.txt` | Unstructured restaurant paragraphs |
| `Recipes.json` | Recipe catalog (`id`, `name`, `cuisine`, …) |
| `user-reviews.json` | Reviews (`reviewId`, `itemId`, `text`, …) |
| `recipe_images/recipe{id}.png` | One image per recipe id |

Public dataset URLs are listed in course notebooks if you need sources.

Parsed paragraphs, structured restaurants, and captions are never stored in `data/raw/`. They are written only to `data/processed/`.

## Pipelines

```bash
connoisseur-import   # recipes, reviews, and images from data/raw/ into processed JSON
connoisseur-parse    # LLM-parse restaurants from raw California-Culinary-Map.txt
connoisseur-caption  # caption only recipes without image_description
connoisseur-reindex  # rebuild Chroma from all processed JSON
```

Processed records are stored in `data/processed/restaurants.json`,
`recipes.json`, and `reviews.json`. Import, parsing, and
captioning skip entities whose IDs or generated fields already exist.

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
- **Ask** — MCP tools + LLM tool calling (stdio MCP server)

### Sample prompts

**Recommend** (paste into *Preferences / history* — one block of free text):

```
I usually gravitate toward Japanese and coastal seafood, not too formal. Last few wins:
Sakura Garden in Little Tokyo and Mar de Cortez in Santa Monica. I want something new
for a date night under $$$, maybe moody or intimate, and a home recipe that fits
the same vibe (light, not heavy on dairy).
```

```
Weeknight dinner for two in DTLA: I love smoke and bold flavors but need one
vegetarian-friendly option. Budget around $$. Also suggest a recipe I could cook
this weekend that matches an industrial steakhouse kind of mood without doing steak.
```

**Ask** (chat messages; the agent can call lookup, vibe search, reviews, recipes, semantic search):

- `What’s the vibe and signature dish at The Gilded Artichoke?`
- `Find restaurants that feel sun-drenched and casual.`
- `Show me a review for Iron & Embers.`
- `Search for spicy Sichuan or noodle dishes in the recipe catalog.`
- `Get the recipe for Chicken Tikka Masala — ingredients and timing.`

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