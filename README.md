# Connoisseur

Multimodal restaurant and recipe recommendation application with LangGraph recommendations, multimodal RAG, and MCP-backed Ask chat.
Derived from the Capstone project of my [IBM RAG and Agentic AI Certificate](https://coursera.org/share/686114f24c66d63c374ad0edcfcc433c)

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev,anthropic]"
copy .env.example .env
```

Set `ANTHROPIC_API_KEY` in `.env` 

Other providers: set `LLM_PROVIDER=openai` or `watsonx` and the matching API keys. For Watsonx: `pip install -e ".[watsonx]"`.

## Data

`data/raw` contains the raw unprocessed files 

| File | Purpose |
|------|---------|
| `California-Culinary-Map.txt` | Unstructured restaurant paragraphs |
| `Recipes.json` | Recipe catalog (`id`, `name`, `cuisine`, …) |
| `user-reviews.json` | Reviews (`reviewId`, `itemId`, `text`, …) |
| `recipe_images/recipe{id}.png` | One image per recipe id |

Parsed paragraphs, structured restaurants, and captions are never stored in `data/raw/`. They are written only to `data/processed/`.

## Pipelines

```bash
connoisseur-import   # recipes, reviews, and images from data/raw/ into processed JSON
connoisseur-parse    # LLM-parse restaurants from raw California-Culinary-Map.txt
connoisseur-caption  # caption only recipes without image_description
connoisseur-reindex  # rebuild Chroma from all processed JSON
```

Add one new entity to processed JSON and the index:

```bash
connoisseur-add restaurant --id 1000200 --file new-restaurant.txt
connoisseur-add recipe --file new-recipe.json
connoisseur-add review --file new-review.json
```

## Run UI

```bash
connoisseur-serve
```

- **Recommend** — LangGraph workflow with real RAG retrieval
- **Ask** — MCP tools + LLM tool calling (stdio MCP server)

### Screenshots

**Recommend**

![Recommend tab](screenshots/Recommend-UI.png)

**Ask**

![Ask tab](screenshots/Ask-UI.png)

### Sample prompts

**Recommend**:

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

