import os, tempfile
from pathlib import Path
import streamlit as st
from ddc.ingest import ingest
from ddc.retrieve import search
from ddc.answer import answer, gemini_llm, NOT_FOUND
from ddc.extract import extract
from ddc.finance import ratios, red_flags

if Path(".env").exists():
    for line in Path(".env").read_text().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            if v.strip(): os.environ[k.strip()] = v.strip()

st.set_page_config(page_title="Due Diligence Copilot")
st.title("Due Diligence Copilot")
st.caption("Upload one company's annual reports. Standalone figures only in the numbers table.")
files = st.file_uploader("Annual report PDFs", type="pdf", accept_multiple_files=True)
if not files: st.stop()

chunks, fins, texts = [], {}, {}
for i, f in enumerate(files):
    guess = next((y for y in range(2015, 2031) if str(y) in f.name), 2025)
    year = int(st.number_input(f"Year of {f.name}", 2000, 2100, guess, key=f"y{i}"))
    path = Path(tempfile.mkdtemp()) / f.name
    path.write_bytes(f.getvalue())
    part = ingest(path, "Company", year)
    chunks += part
    texts[year] = " ".join(c.text for c in part if c.section == "auditor_report")
    fins[year], missing = extract(path, year)
    if missing: st.warning(f"{f.name}: could not read {', '.join(missing)}")

st.header("Ask a question")
year = st.selectbox("Year", sorted({c.year for c in chunks}, reverse=True))
q = st.text_input("Question", placeholder="What is the revenue from operations?")
if q:
    hits = search(chunks, q, year=year)
    if os.getenv("GEMINI_API_KEY") and os.getenv("GEMINI_MODEL"):
        out = answer(q, hits, llm=gemini_llm)
        st.write(out["answer"])
        for c in out["citations"]: st.caption(f"[{c['ref']}] {c['doc']}, page {c['page']}")
    elif hits and hits[0][1] >= 0.5:
        c = hits[0][0]
        st.info("No Gemini key, so here is the best matching page.")
        st.text(c.text)
        st.caption(f"{c.doc}, page {c.page}")
    else:
        st.write(NOT_FOUND)

good = sorted(y for y, f in fins.items() if f)
if good:
    st.header("Key ratios")
    table = {str(y): {k: None if v is None else round(v, 2)
                      for k, v in ratios(fins[y]).items()} for y in good}
    st.dataframe(table)
    report = ["# Due diligence summary", "", "## Ratios"]
    report += [f"- FY{y}: {table[str(y)]}" for y in good]
    st.header("Red flags")
    for old, new in zip(good, good[1:]):
        flags = red_flags(fins[old], fins[new], texts[new]) or ["None found by these checks"]
        st.subheader(f"FY{old} to FY{new}")
        report += ["", f"## Flags FY{old} to FY{new}"]
        for flag in flags:
            st.write("- " + flag)
            report.append("- " + flag)
    st.download_button("Download summary", "\n".join(report), "summary.md")
