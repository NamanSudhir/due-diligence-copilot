from ddc.ingest import Chunk
from ddc.retrieve import search

def test_year_filter():
    chunks = [Chunk("a.pdf", "T", y, 1, "notes", "standalone", "revenue from operations")
              for y in (2024, 2025)]
    assert [c.year for c, _ in search(chunks, "revenue", year=2025)] == [2025]
    assert search(chunks, "revenue", basis="consolidated") == []
