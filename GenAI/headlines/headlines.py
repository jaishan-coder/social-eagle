import requests
from bs4 import BeautifulSoup

URL = "https://www.bbc.com/news"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                         "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"}

page = requests.get(URL, headers=HEADERS, timeout=10)
if page.status_code != 200:
    print(f"Could not load the page (status {page.status_code}).")
    raise SystemExit

soup = BeautifulSoup(page.text, "html.parser")

# Found with right-click > Inspect: every BBC headline is <h2 data-testid="card-headline">
items = soup.select('h2[data-testid="card-headline"]')

headlines = []
for item in items:
    text = item.get_text(strip=True)
    if text and text not in headlines:      # skip empty and duplicate headlines
        headlines.append(text)

if len(headlines) < 5:
    print(f"Only found {len(headlines)} headlines (the page layout may have changed).")

for i, headline in enumerate(headlines[:5], start=1):
    print(f"{i}. {headline}")
