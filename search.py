# search.py
from duckduckgo_search import DDGS
import wikipedia

def search_duckduckgo(query):
    with DDGS() as ddgs:
        results = ddgs.text(query)
        return "\n".join([r["body"] for r in results][:3])

def search_wikipedia(query):
    try:
        return wikipedia.summary(query, sentences=3)
    except Exception as e:
        return f"No Wikipedia summary found: {e}"
