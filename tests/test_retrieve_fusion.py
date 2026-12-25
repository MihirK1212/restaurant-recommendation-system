from connoisseur.rag.retrieve import _rrf


def test_rrf_combines_ranks():
    score = _rrf([1, 2])
    assert score > _rrf([5])