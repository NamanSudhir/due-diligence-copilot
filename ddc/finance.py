import re
from pydantic import BaseModel

TO_CRORE = {"crore": 1, "lakh": 0.01, "million": 0.1, "thousand": 0.0001, "rupee": 1e-7}

def to_crore(value, unit): return value * TO_CRORE[unit]

class Financials(BaseModel):  # all money in crore
    year: int
    revenue: float; ebit: float; pat: float; cfo: float
    receivables: float; debt: float; equity: float
    total_assets: float; total_liabilities: float  # liabilities exclude equity
    current_assets: float; current_liabilities: float
    related_party: float = 0

    def balances(self, tolerance=0.005):
        gap = self.total_assets - self.total_liabilities - self.equity
        return abs(gap) <= tolerance * abs(self.total_assets)

def div(a, b): return a / b if b > 0 else None
def growth(new, old): return (new - old) / old if old > 0 else None

def ratios(f):  # ROE and ROCE use closing balances
    return {"net_margin": div(f.pat, f.revenue), "ebit_margin": div(f.ebit, f.revenue),
            "roe": div(f.pat, f.equity), "roce": div(f.ebit, f.equity + f.debt),
            "debt_equity": div(f.debt, f.equity),
            "current_ratio": div(f.current_assets, f.current_liabilities),
            "cash_conversion": div(f.cfo, f.pat)}

def red_flags(old, new, auditor_text=""):
    flags = []
    if new.pat > old.pat and new.cfo < old.cfo:
        flags.append("Profit up while operating cash flow fell")
    rec, rev = growth(new.receivables, old.receivables), growth(new.revenue, old.revenue)
    if rec is not None and rev is not None and rec > rev:
        flags.append("Receivables growing faster than revenue")
    if new.debt > old.debt: flags.append("Debt is rising")
    if re.search(r"\b(qualified|adverse) opinion\b|disclaimer of opinion", auditor_text, re.I):
        flags.append("Possible auditor qualification: read the report")
    if new.related_party > 0.10 * new.revenue:  # 10% is an adjustable assumption
        flags.append("Large related-party transactions")
    if not new.balances(): flags.append("Balance sheet does not balance: check extraction")
    return flags
