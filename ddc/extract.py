import re
from ddc.finance import Financials

LABELS = {"revenue": "Revenue from operations", "ebit": "EBIT", "pat": "Profit after tax",
 "cfo": "Net cash from operating activities", "receivables": "Trade receivables",
 "debt": "Total debt", "equity": "Total equity", "total_assets": "Total assets",
 "total_liabilities": "Total liabilities", "current_assets": "Current assets",
 "current_liabilities": "Current liabilities", "related_party": "Related party transactions"}

def extract(path, year):
    """Simple line matching. Works for the sample layout; real reports will need more."""
    import pymupdf
    with pymupdf.open(path) as pdf:
        text = "\n".join(p.get_text() for p in pdf)
    found, missing = {}, []
    for field, label in LABELS.items():
        m = re.search(rf"^{label}\s+([\d,]+(?:\.\d+)?)\s*$", text, re.M | re.I)
        if m: found[field] = float(m[1].replace(",", ""))
        else: missing.append(label)
    if missing or "in crore" not in text.lower():
        return None, missing or ["unit (crore)"]
    return Financials(year=year, **found), []
