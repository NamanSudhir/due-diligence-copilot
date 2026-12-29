import pymupdf
from ddc.ingest import ingest

def test_metadata(tmp_path):  # synthetic PDF, not real company data
    pdf = pymupdf.open()
    for t in ["Consolidated Balance Sheet\nTotal assets 100", "Total equity 60"]:
        pdf.new_page().insert_text((50, 50), t)
    pdf.save(tmp_path / "a.pdf")
    c = ingest(tmp_path / "a.pdf", "TestCo", 2025)
    assert [x.page for x in c] == [1, 2]
    assert all(x.basis == "consolidated" and x.section == "balance_sheet" for x in c)
