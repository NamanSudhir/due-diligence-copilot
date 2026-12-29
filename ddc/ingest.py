import re
from dataclasses import dataclass
from pathlib import Path
import pdfplumber, pymupdf

SECTIONS = {"balance_sheet": r"balance sheet", "profit_loss": r"statement of profit and loss",
            "cash_flow": r"(cash flow statement|statement of cash flows?)",
            "auditor_report": r"independent auditor.?s.? report", "notes": r"notes (to|forming)",
            "directors_report": r"(directors|board).{0,3} report",
            "mdna": r"management discussion"}

@dataclass
class Chunk:
    doc: str; company: str; year: int; page: int
    section: str; basis: str; text: str

def detect(text, section, basis):
    """Read the page heading; otherwise carry the previous page's labels forward."""
    head = text[:400].lower()
    for name, pattern in SECTIONS.items():
        if re.search(pattern, head):
            section = name
            break
    if re.search(r"\bconsolidated\b", head): basis = "consolidated"
    elif re.search(r"\bstandalone\b", head): basis = "standalone"
    if section in ("directors_report", "mdna"): basis = "unknown"
    return section, basis

def ingest(path, company, year):
    chunks, section, basis = [], "other", "unknown"
    with pymupdf.open(path) as pdf, pdfplumber.open(path) as tables:
        for i, page in enumerate(pdf):
            text = page.get_text().strip()
            section, basis = detect(text, section, basis)
            rows = [" | ".join(c or "" for c in row)
                    for t in tables.pages[i].extract_tables() for row in t]
            body = "\n".join([text] + rows)
            # 1500-character windows with overlap; a chunk never crosses a page
            for start in range(0, len(body), 1300):
                chunks.append(Chunk(Path(path).name, company, year, i + 1,
                                    section, basis, body[start:start + 1500]))
    return chunks
