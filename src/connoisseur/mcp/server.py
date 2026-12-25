from __future__ import annotations

from fastmcp import FastMCP

from connoisseur.services.lookup import LookupService
from connoisseur.services.search import SearchService

mcp = FastMCP("connoisseur")
_lookup = LookupService()
_search = SearchService()


@mcp.tool()
def get_restaurant_info(restaurant_name: str) -> str:
    """Look up restaurants by name."""
    return _lookup.get_restaurant_info(restaurant_name)


@mcp.tool()
def recommend_by_vibe(vibe: str) -> str:
    """Find restaurants matching a vibe or atmosphere keyword."""
    return _lookup.recommend_by_vibe(vibe)


@mcp.tool()
def get_review(restaurant_name: str) -> str:
    """Get a review for a restaurant by name."""
    return _lookup.get_review(restaurant_name)


@mcp.tool()
def semantic_search(query: str) -> str:
    """Semantic search over restaurants and recipes."""
    return _search.semantic_search(query)


@mcp.tool()
def get_recipe(recipe_name: str) -> str:
    """Find a recipe by partial name."""
    return _lookup.get_recipe(recipe_name)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()