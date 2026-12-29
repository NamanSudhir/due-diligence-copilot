from ddc.finance import Financials, red_flags, to_crore

def make(**kw):  # synthetic numbers
    base = dict(year=2024, revenue=100, ebit=20, pat=10, cfo=12, receivables=10, debt=5,
                equity=60, total_assets=100, total_liabilities=40,
                current_assets=50, current_liabilities=25)
    return Financials(**{**base, **kw})

def test_units_and_flags():
    assert to_crore(250, "lakh") == 2.5
    assert red_flags(make(), make()) == []
    flags = red_flags(make(), make(pat=15, cfo=8, receivables=20), "Unqualified opinion")
    assert len(flags) == 2
