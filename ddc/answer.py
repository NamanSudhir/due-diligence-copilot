import os, re

NOT_FOUND = "Not found in the reports."

def mock_llm(prompt): return "Mock answer [1]"

def gemini_llm(prompt):
    from google import genai
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    return client.models.generate_content(model=os.environ["GEMINI_MODEL"], contents=prompt).text

def answer(question, hits, llm=mock_llm, min_score=0.5):
    """min_score: 0.5 suits the word-overlap fallback; tune it for the reranker."""
    if not hits or hits[0][1] < min_score:
        return {"answer": NOT_FOUND, "citations": []}
    context = "\n\n".join(f"[{n}] ({c.year}, {c.basis}) {c.text}"
                          for n, (c, _) in enumerate(hits, 1))
    reply = llm("Answer only from the sources and cite them as [n]. If they do not "
                f"contain the answer, reply '{NOT_FOUND}'\n\n{context}\n\nQuestion: {question}")
    used = sorted({int(n) for n in re.findall(r"\[(\d+)\]", reply)})
    cites = [{"doc": hits[n-1][0].doc, "page": hits[n-1][0].page, "ref": n}
             for n in used if 0 < n <= len(hits)]
    if not cites: return {"answer": NOT_FOUND, "citations": []}  # uncited = rejected
    return {"answer": reply, "citations": cites}
