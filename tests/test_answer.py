from ddc.answer import answer, NOT_FOUND
from ddc.ingest import Chunk

C = Chunk("a.pdf", "T", 2025, 7, "notes", "standalone", "x")

def test_cites_page():
    assert answer("q", [(C, 0.9)])["citations"][0]["page"] == 7

def test_abstains():
    assert answer("q", [(C, 0.1)])["answer"] == NOT_FOUND
    assert answer("q", [(C, 0.9)], llm=lambda p: "guess [9]")["answer"] == NOT_FOUND
