import runpy
from ddc.extract import extract
from ddc.finance import red_flags

def test_samples_end_to_end():
    runpy.run_path("make_samples.py")
    old, new = (extract(f"samples/SampleIndustries_{y}.pdf", y)[0] for y in (2024, 2025))
    assert new.revenue == 1300 and new.balances()
    assert len(red_flags(old, new, "Qualified opinion")) == 5
