# He scrapes the 'web'! Get it?  
from .query_generator import generate_query_with_subprocess
from .url_generator import *
from .summarizer import *
import random
DDGS_BOOST, BRAVE_BOOST = 5, 0 #I haven't gotten an API Key yet
ENGINES = ["ddgs"] * DDGS_BOOST + ["brave"] * BRAVE_BOOST
def scrape_web(query):
    queries = []
    try:
        queries = generate_query_with_subprocess(query)
    except Exception:
        queries = generate_query_with_subprocess(query)[1]

    if not queries:
        queries = [query]

    results = []

    for q in queries:
        engine = random.choice(ENGINES)

        if engine == "ddgs":
            results.extend(search_ddgs(q, maxr=3))

        elif engine == "brave":
            results.extend(search_brave(q, max_results=3, api_key=BRAVE_API_KEY))

    final_results = []

    for r in results:
        url = r.get("url")

        if not is_valid_url(url):
            continue

        if len(r.get("content", "")) > 200:
            final_results.append(r)
        else:
            continue

    return summarize_context(final_results)

def test():
    queries = ["What caused the fall of the Roman Empire", "AI trends in 2026"]
    for question in queries:
        print(scrape_web(question))
if __name__ == "__main__":
    test()