from playwright.sync_api import sync_playwright, TimeoutError

SCORE = "#miniscore-branding-container .text-xl"   # found with right-click > Inspect

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)

    # Cricbuzz blocks the default headless browser, so act like normal Chrome
    page = browser.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                                       "Chrome/131.0.0.0 Safari/537.36")

    # Open Cricbuzz and go to the first match in the top bar
    page.goto("https://www.cricbuzz.com/", wait_until="domcontentloaded")
    match = page.wait_for_selector('a[href^="/live-cricket-scores/"]')
    page.goto("https://www.cricbuzz.com" + match.get_attribute("href"),
              wait_until="domcontentloaded")

    # Wait for the score to appear (no fixed sleep)
    try:
        page.wait_for_selector(SCORE, timeout=15000)
        score = page.inner_text(SCORE)
        print(" ".join(score.split()))
    except TimeoutError:
        print("No live match right now.")

    page.screenshot(path="score.png")
    print("saved score.png")
    browser.close()