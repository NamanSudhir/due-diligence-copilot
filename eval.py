"""Scores keyword search on the FICTIONAL sample reports. Run: python eval.py"""
import runpy, time
from ddc.ingest import ingest
from ddc.retrieve import search
from ddc.extract import extract, LABELS
from ddc.finance import ratios, red_flags

S = runpy.run_path("make_samples.py")  # rebuilds samples; gives the true values
chunks, fins, auditor = [], {}, {}
for y in S["DATA"]:
    path = f"samples/SampleIndustries_{y}.pdf"
    part = ingest(path, "Sample", y)
    chunks += part
    fins[y] = extract(path, y)[0]
    auditor[y] = " ".join(c.text for c in part if c.section == "auditor_report")

page_of = {i: n for n, (_, rows) in enumerate(S["PAGES"], 1) for i in rows}
answerable = [(f"What is the {name.lower()}?", y, page_of[i])
              for y in S["DATA"] for i, name in enumerate(S["NAMES"])]
answerable += [("What is the auditor opinion?", y, 5) for y in S["DATA"]]
unanswerable = [(q, y) for y in S["DATA"] for q in (
    "What is the dividend per share?", "Who is the chief executive officer?",
    "What is the total number of employees?", "What is the profit from exports?")]

hit1 = hit3 = answered = refused = 0
start = time.perf_counter()
for q, y, page in answerable:
    hits = search(chunks, q, year=y)
    pages = [c.page for c, _ in hits]
    hit1 += pages[0] == page
    hit3 += page in pages[:3]
    answered += hits[0][1] >= 0.5
for q, y in unanswerable:
    refused += search(chunks, q, year=y)[0][1] < 0.5
ms = (time.perf_counter() - start) * 1000 / (len(answerable) + len(unanswerable))

n, u = len(answerable), len(unanswerable)
print(f"Questions: {n + u} ({n} answerable, {u} not answerable)")
print(f"Right page first:    {hit1}/{n} = {hit1/n:.0%}")
print(f"Right page in top 3: {hit3}/{n} = {hit3/n:.0%}")
print(f"Attempted answerable questions: {answered}/{n} = {answered/n:.0%}")
print(f"Correctly said not found: {refused}/{u} = {refused/u:.0%}")
print(f"Average search time: {ms:.2f} ms")
good = sum(getattr(fins[y], f) == S["DATA"][y][i]
           for y in S["DATA"] for i, f in enumerate(LABELS))
print(f"Numbers extracted correctly: {good}/{len(LABELS) * len(S['DATA'])}")
for y, f in fins.items():
    print(y, {k: round(v, 2) for k, v in ratios(f).items()})
for a, b in ((2023, 2024), (2024, 2025)):
    print(a, "->", b, red_flags(fins[a], fins[b], auditor[b]))
