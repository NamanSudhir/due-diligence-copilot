"""Makes three FICTIONAL annual reports for practice. Not real company data."""
from pathlib import Path
import pymupdf

Path("samples").mkdir(exist_ok=True)

DATA = {  # amounts in crore
 2023: [1000,150,90,110,120,200,500,900,400,400,200,30],
 2024: [1150,175,108,95,170,260,590,1070,480,470,240,60],
 2025: [1300,200,125,70,260,350,690,1300,610,560,300,150]}
NAMES = ["Revenue from operations","EBIT","Profit after tax","Net cash from operating activities",
 "Trade receivables","Total debt","Total equity","Total assets","Total liabilities",
 "Current assets","Current liabilities","Related party transactions"]
PAGES = [("Statement of Profit and Loss", [0,1,2]), ("Balance Sheet", [4,5,6,7,8,9,10]),
         ("Cash Flow Statement", [3]), ("Notes to the accounts", [11])]

for year, values in DATA.items():
    pdf = pymupdf.open()
    for title, rows in PAGES:
        lines = [f"Standalone {title}", "SAMPLE: fictional company, Rs in crore", f"FY {year}"]
        lines += [f"{NAMES[i]} {values[i]}" for i in rows]
        pdf.new_page().insert_text((50, 60), "\n".join(lines))
    pdf.new_page().insert_text((50, 60), "Independent Auditor's Report\nSAMPLE\n" +
        ("Qualified opinion: inventory could not be verified." if year == 2025
         else "Unmodified opinion."))
    pdf.save(f"samples/SampleIndustries_{year}.pdf")
