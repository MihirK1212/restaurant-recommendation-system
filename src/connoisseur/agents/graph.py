from __future__ import annotations

import json
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from connoisseur.agents.prompts import system_prompt
from connoisseur.llm import get_llm
from connoisseur.rag.retrieve import Retriever
from connoisseur.schemas.rag import RetrievedHit
from connoisseur.schemas.recommendation import RecommendationResult, UserProfile
from connoisseur.services.search import SearchService
from connoisseur.stores.data import DataStore


class RecommendState(TypedDict, total=False):
    user_input: str
    user_profile: dict[str, Any]
    hits: list[dict[str, Any]]
    trend_analysis: dict[str, Any]
    style_analysis: dict[str, Any]
    nutrition_analysis: dict[str, Any]
    final_recommendations: dict[str, Any]


def _llm_json(agent_key: str, user: str) -> dict[str, Any]:
    llm = get_llm()
    raw = llm.complete(
        [
            {"role": "system", "content": system_prompt(agent_key)},
            {"role": "user", "content": user},
        ]
    )
    text = raw.strip().removeprefix("```json").removesuffix("```").strip()
    return json.loads(text)


def node_profile(state: RecommendState) -> dict[str, Any]:
    user = f"""Analyze and return JSON UserProfile fields:
            favorite_cuisines, dietary_restrictions, dining_occasions, price_range,
            adventurousness_score, flavor_preferences, summary.

            User data:
            {state['user_input']}"""
    data = _llm_json("user_profile_generator", user)
    profile = UserProfile.model_validate(data)
    return {"user_profile": profile.model_dump()}


def node_retrieve(state: RecommendState) -> dict[str, Any]:
    profile = state.get("user_profile", {})
    parts = [
        " ".join(profile.get("favorite_cuisines", [])),
        " ".join(profile.get("flavor_preferences", [])),
        profile.get("summary", ""),
        state.get("user_input", ""),
    ]
    query = " ".join(p for p in parts if p).strip() or state["user_input"]
    search = SearchService(store=DataStore(), retriever=Retriever())
    hits = search.semantic_search_hits(query, k=10)
    return {"hits": [h.model_dump() for h in hits]}


def _hits_block(state: RecommendState) -> str:
    hits = [RetrievedHit.model_validate(h) for h in state.get("hits", [])]
    return Retriever.format_hits(hits)


def node_trends(state: RecommendState) -> dict[str, Any]:
    user = f"""Profile: {json.dumps(state.get('user_profile', {}))}
            Candidates:
            {_hits_block(state)}
            Return JSON: {{"trends": [{{"name": str, "description": str}}]}}
            Use only provided candidates."""
    return {"trend_analysis": _llm_json("food_trend_analyst", user)}


def node_styles(state: RecommendState) -> dict[str, Any]:
    user = f"""Profile: {json.dumps(state.get('user_profile', {}))}
            Candidates:
            {_hits_block(state)}
            Return JSON: {{"cuisine_types": [], "style_matches": [], "recommendations": []}}"""
    return {"style_analysis": _llm_json("food_style_expert", user)}


def node_nutrition(state: RecommendState) -> dict[str, Any]:
    user = f"""Profile: {json.dumps(state.get('user_profile', {}))}
            Candidates:
            {_hits_block(state)}
            Return JSON: {{"compliant_items": [], "flagged_items": [], "nutritional_highlights": []}}"""
    return {"nutrition_analysis": _llm_json("nutrition_expert", user)}


def node_synthesize(state: RecommendState) -> dict[str, Any]:
    user = f"""Profile: {json.dumps(state.get('user_profile', {}))}
            Candidates (use only these ids):
            {_hits_block(state)}
            Trends: {json.dumps(state.get('trend_analysis', {}))}
            Styles: {json.dumps(state.get('style_analysis', {}))}
            Nutrition: {json.dumps(state.get('nutrition_analysis', {}))}

            Return JSON matching RecommendationResult:
            restaurants: [{{"id": str, "name": str, "kind": "restaurant", "reasoning": str}}]
            recipes: [{{"id": str, "name": str, "kind": "recipe", "reasoning": str}}]
            Top 5 each. ids must come from candidates."""
    data = _llm_json("recommendation_expert", user)
    result = RecommendationResult.model_validate(data)
    return {"final_recommendations": result.model_dump()}


def build_recommendation_graph():
    g = StateGraph(RecommendState)
    g.add_node("profile", node_profile)
    g.add_node("retrieve", node_retrieve)
    g.add_node("trends", node_trends)
    g.add_node("styles", node_styles)
    g.add_node("nutrition", node_nutrition)
    g.add_node("synthesize", node_synthesize)

    g.add_edge(START, "profile")
    g.add_edge("profile", "retrieve")
    g.add_edge("retrieve", "trends")
    g.add_edge("retrieve", "styles")
    g.add_edge("retrieve", "nutrition")
    g.add_edge(["trends", "styles", "nutrition"], "synthesize")
    g.add_edge("synthesize", END)
    return g.compile()


def run_recommendation(user_input: str) -> RecommendState:
    graph = build_recommendation_graph()
    return graph.invoke({"user_input": user_input})


def format_recommendation_markdown(state: RecommendState) -> str:
    rec = state.get("final_recommendations") or {}
    lines = ["## Restaurants"]
    for item in rec.get("restaurants", []):
        lines.append(f"- **{item.get('name')}** (`{item.get('id')}`): {item.get('reasoning')}")
    lines.append("## Recipes")
    for item in rec.get("recipes", []):
        lines.append(f"- **{item.get('name')}** (`{item.get('id')}`): {item.get('reasoning')}")
    return "\n".join(lines)