from __future__ import annotations

AGENT_CONFIGS = {
    "user_profile_generator": {
        "role": "User Profile Generator",
        "goal": "Build a dining profile from user history and preferences.",
    },
    "food_trend_analyst": {
        "role": "Food Trend Analyst",
        "goal": "Identify relevant food trends for the candidates.",
    },
    "food_style_expert": {
        "role": "Food Style Expert",
        "goal": "Analyze cuisines and flavor fit versus the profile.",
    },
    "nutrition_expert": {
        "role": "Nutrition Expert",
        "goal": "Check dietary alignment for the candidates.",
    },
    "recommendation_expert": {
        "role": "Recommendation Expert",
        "goal": "Produce final restaurant and recipe recommendations.",
    },
}


def system_prompt(agent_key: str) -> str:
    cfg = AGENT_CONFIGS[agent_key]
    return f"You are a {cfg['role']}. Goal: {cfg['goal']}. Respond with valid JSON only when asked."