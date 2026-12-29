# Due Diligence Copilot

Upload several years of one company's annual reports and get page-cited answers, key ratios, year-on-year red flags and a downloadable summary.

It runs without an API key: questions return the best-matching page. Add a Gemini key to get written answers with citations.

## Try it in two minutes

```bash
git clone https://github.com/NamanSudhir/due-diligence-copilot.git
cd due-diligence-copilot
pip install -r requirements.txt
streamlit run app.py
```

Upload the three PDFs in `samples/` and ask, for example, "What is the revenue from operations?" On Windows you can double-click `start.bat` instead. Needs Python 3.10 or newer.

**Optional Gemini answers:** copy `.env.example` to `.env` and fill in `GEMINI_API_KEY` and `GEMINI_MODEL`.

## How it works

1. **Ingest** (`ddc/ingest.py`): reads text and tables page by page, and labels each chunk with its year, section and standalone/consolidated basis.
2. **Retrieve** (`ddc/retrieve.py`): filters by year, then ranks with BM25 keyword search. Dense search (MiniLM + FAISS) and a cross-encoder reranker are implemented as options but not switched on in the app.
3. **Answer** (`ddc/answer.py`): says "Not found in the reports" when the match is weak, and rejects any model answer that cites no source.
4. **Extract and analyse** (`ddc/extract.py`, `ddc/finance.py`): pulls 12 figures per report, computes seven ratios and checks for red flags such as profit rising while operating cash flow falls.

## Evaluation

`python eval.py` scores keyword search on three **fictional** sample reports:

| Check | Result |
|---|---|
| Right page ranked first | 36/39 (92%) |
| Right page in top 3 | 39/39 (100%) |
| Correctly said "not found" | 9/12 (75%) |
| Figures extracted correctly | 36/36 |

The samples are short and cleanly laid out, so expect lower scores on real reports.

## Limitations

- Figure extraction matches the sample layout. Real annual reports vary and will need more robust table parsing.
- The ratio table expects standalone figures in ₹ crore.
- Red flags are prompts for a closer look, not conclusions or investment advice.

## Tests

```bash
python -m pytest -q
```
