from nimbo.answer import NimboAnswer, check_citations

HITS = [("planos-e-precos#plano-pro", 0.91, "texto")]


def test_citacao_valida():
    r = NimboAnswer(status="answered", answer="...", citations=["planos-e-precos#plano-pro"])
    assert check_citations(r, HITS) == "answered"


def test_citacao_forjada():
    r = NimboAnswer(status="answered", answer="...", citations=["inventado#secao"])
    assert check_citations(r, HITS) == "citation_invalid"


def test_answered_sem_citacao():
    r = NimboAnswer(status="answered", answer="...", citations=[])
    assert check_citations(r, HITS) == "citation_invalid"


def test_unknown_passa():
    r = NimboAnswer(status="unknown", answer="", citations=[])
    assert check_citations(r, HITS) == "unknown"