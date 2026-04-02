from ddgs import DDGS
import wikipedia, requests, time, random
from playwright.sync_api import sync_playwright
from playwright_stealth import *
from bs4 import BeautifulSoup
# Use playwright stealth later
USER_AGENTS = [
    # Windows Chrome
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/119.0.0.0 Safari/537.36",

    # Mac Chrome
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",

    # Firefox
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",

    # Linux
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/118.0.0.0 Safari/537.36",
] * 20  #
BRIGHT_DATA_API_KEY = ""
BANNED_SITES=["youtube.com", "facebook.com", "instagram.com", "linkedin.com", "google.com", "bing.com", "yahoo.com"] #  Add sites that bright data requires premium features for
BRAVE_API_KEY = ""

def get_headers():
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": "en-US,en;q=0.9"
    }

def is_valid_url(url):
    if not url:
        return False

    for banned in BANNED_SITES:
        if banned in url:
            return False

    return True
def search_ddgs(query, maxr=5):
    results = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=maxr):
                results.append({
                    "id": f"ddgs_{r.get('title')}",
                    "title": r.get("title"),
                    "url": r.get("href"),
                    "source": "ddgs", 
                    "snippet": r.get("body")[:300],
                    "content": r.get("body"),
                })
    except Exception as error:
        print(f"DDGS error: { error }")
    return results

def search_brave(query, max_results=5, api_key=BRAVE_API_KEY):
    url = "https://api.search.brave.com/res/v1/web/search"

    headers = {
        "Accept": "application/json",
        "X-Subscription-Token": api_key,
    }

    params = {
        "q": query,
        "count": max_results
    }

    results = []

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        data = response.json()

        for item in data.get("web", {}).get("results", []):
            results.append({
                "id": f"brave_{item.get('title')}",
                "title": item.get("title"),
                "url": item.get("url"),
                "source": "brave",
                "snippet": item.get("description"),
                "content": item.get("description"),  # short but useful
            })

    except Exception as e:
        print(f"[BRAVE ERROR] {e}")

    return results

def wikipedia_context(query: str, max_titles:int = 5, summary_word_count: int =300):
    """
    Fetch contextual information from Wikipedia.

    Args:
        query (str): Topic to search
        sentences (int): Number of summary sentences

    Returns:
        dict
    """
    try:
        results = []
        titles = wikipedia.search(query)[:max_titles]
        for story_title in titles:
            try:
                page = wikipedia.page(story_title)
                results.append({
                        "id": f"wiki_{ story_title }",
                        "source": "wikipedia",
                        "title": page.title,
                        "snippet": page.summary[:summary_word_count],
                        "url": page.url,
                        "content": page.content[:2000]
                    })
            except Exception as error:
                print(f"Wikipedia error while processing { story_title }. Error: { error }")
                continue
        return results
    except wikipedia.exceptions.DisambiguationError as e:
        # Pick first option if ambiguous
        try:
            results = []
            options =  e.options[:max_titles]
            for option in options:
                try:
                    page = wikipedia.page(option)
                    results.append({
                        "id": f"wiki_{ option }",
                        "source": "wikipedia",
                        "title": page.title,
                        "snippet": page.summary[:300],
                        "url": page.url,
                        "content": page.content[:2000]  
                    })
                except Exception as error:
                    print(f"Error while processing { option }: { error }")
        except Exception as inner_e:
            print(f"[WIKI DISAMBIGUATION ERROR] {inner_e}")

    except Exception as e:
        print(f"[WIKI ERROR] {e}")

    return {}


def human_behavior(page, repeat: int = 3, url: str ='apples and dogs'):
    behaviours = ['a', 'b', 'c', 'd', 'e']
    for _ in range(random.randint((repeat - 1), (repeat + 1))):
        behaviour = random.choice(behaviours)
        if behaviour == 'a':
            page.mouse.move(random.randint(0, 800), random.randint(0, 600))
        elif behaviour == 'b':
            page.mouse.wheel(0, random.randint(0, 800))
        elif behaviour == 'c':
            time.sleep(random.uniform(1, 3))
        elif behaviour == 'd':
            time.sleep(random.uniform(1, 3))
            page.goto(url[random.randint(0, 1):random.randint(1, url.len())])
            page.mouse.wheel(0, random.randint(0, 800))
            page.goto(url)
            page.mouse.move(random.randint(0, 800), random.randint(0, 600))
        elif behaviour == 'e':
            page.mouse.move(random.randint(0, 800), random.randint(0, 600))
            time.sleep(random.uniform(1, 3))
            page.goto(url[random.randint(0, 1):random.randint(1, len(url))])
            time.sleep(random.uniform(1, 3))
            page.mouse.wheel(0, random.randint(0, 800))
            time.sleep(random.uniform(1, 3))
            page.goto(url)
            time.sleep(random.uniform(1, 3))
            page.mouse.move(random.randint(0, 800), random.randint(0, 600))
            time.sleep(random.uniform(1, 3))


def is_suspicious(content: str):
    """
    Detect bot blocking / empty / suspicious responses
    """
    if not content or len(content.strip()) < 200:
        return True

    suspicious_keywords = [
        "captcha",
        "access denied",
        "forbidden",
        "blocked",
        "verify you are human",
        "cloudflare"
    ]

    content_lower = content.lower()
    return any(keyword in content_lower for keyword in suspicious_keywords)


def fetch_with_brightdata(url: str, api_key: str):
    """
    Fallback scraping using Bright Data proxy
    """
    proxy_url = f"http://{api_key}@zproxy.lum-superproxy.io:22225"

    try:
        response = requests.get(
            url,
            proxies={
                "http": proxy_url,
                "https": proxy_url
            },
            timeout=20
        )
        return response.text
    except Exception as e:
        print(f"[BRIGHT DATA ERROR] {e}")
        return ""




def scrape_site(url, api_key=BRIGHT_DATA_API_KEY):
    scraped_data = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )

        context = browser.new_context(
            user_agent=random.choice(USER_AGENTS)
        )

        page = context.new_page()

        # 🥷 APPLY STEALTH
        stealth_sync(page)

        TIMEOUT = 8000

        try:
            page.goto(url, timeout=TIMEOUT, wait_until="domcontentloaded")
            page.wait_for_timeout(random.randint(2000, 4000))

            human_behavior(page, 3, url=url)

            content = page.content()

            if is_suspicious(content):
                print(f" -> Blocked or suspicious: {url}")
                browser.close()
                return []

            soup = BeautifulSoup(content, "html.parser")

            text = soup.get_text(separator=" ", strip=True)

            scraped_data.append({
                "url": url,
                "title": soup.title.string if soup.title else None,
                "content": text[:5000],
                "snippet": text[:300],
                "source": "playwright",
                "id": f"playwright_{url}"
            })

        except Exception as error:
            print(f"Playwright error in {url}: {error}")

        browser.close()

    return scraped_data

def scrape_bing(query):
    return scrape_site(f"https://www.bing.com/search?q={query}", api_key=None)

def main_loop():
    query = input("Enter search query: ").strip()
    if not query:
        print("No query provided.")
        return

    all_results = []

    print("\n[1] Searching with DDGS...")
    ddgs_results = search_ddgs(query, maxr=5) or []
    print(f"Found {len(ddgs_results)} DDGS results")

    print("\n[2] Fetching Wikipedia context...")
    wiki_results = wikipedia_context(query) or []
    print(f"Found {len(wiki_results)} Wikipedia results")

    all_results.extend(wiki_results)

    print("\n[3] Searching with Brave...")
    brave_results = search_brave(query=query, max_results=5, api_key=BRAVE_API_KEY) or []
    print(f"Found {len(brave_results)} Brave results")

    print("\n[4] Scraping Bing...")
 
    scraped = scrape_bing(query, api_key="")  # No Bright Data

    if not scraped:
        print(" -> Failed or blocked")
        

    for item in scraped:
        if is_suspicious(item.get("content", "")):
            print(" -> Suspicious content skipped")
            continue

        all_results.append(item)
        print(" -> Success")

        # Small delay to mimic human behavior
        time.sleep(random.uniform(1, 3))

    print("\n[4] Final Results Summary")
    print(f"Total collected items: {len(all_results)}\n")

    for i, res in enumerate(all_results, 1):
        print(f"{i}. {res.get('title')}")
        print(f"   Source: {res.get('source')}")
        print(f"   URL: {res.get('url')}")
        print(f"   Snippet: {res.get('snippet')[:150]}")
        print("-" * 60)

    return all_results

if __name__ == "__main__":
    main_loop()