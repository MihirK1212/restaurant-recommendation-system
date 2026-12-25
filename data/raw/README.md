# Raw data inputs

Place course dataset files here before running `connoisseur-import`.

Required for a full run:

- `California-Culinary-Map.txt`
- `Recipes.json`
- `user-reviews.json` (or `Synthetic-User-Reviews.json`)
- `recipe_images/recipe{id}.png`

Optional:

- `structured-restaurants.json`
- `augmented-user-review.json`

Dataset URLs are in the IBM Skills Network course notebooks; this application does not download or read `Course Assignments/`.

`connoisseur-import` normalizes these inputs into:

- `data/processed/restaurants.json`
- `data/processed/recipes.json`
- `data/processed/reviews.json`
- `data/processed/culinary-map.json`

Records are keyed by their entity IDs. Re-running import skips IDs already
present in the processed files.