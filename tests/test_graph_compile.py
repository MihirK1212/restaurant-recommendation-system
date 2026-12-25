from connoisseur.agents.graph import build_recommendation_graph


def test_graph_compiles():
    graph = build_recommendation_graph()
    assert graph is not None