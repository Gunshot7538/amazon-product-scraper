"""
Amazon Product Scraper
Scrapes product search results from Amazon India and saves the raw HTML
of each product card to data/ for later parsing by parse_data.py.
"""

import os
import time
import argparse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By


def scrape(query: str, pages: int = 4, headless: bool = True) -> int:
    """Scrape Amazon search results for `query` across `pages` pages of results."""
    os.makedirs("data", exist_ok=True)

    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)

    file_count = 0
    try:
        for page in range(1, pages + 1):
            url = f"https://www.amazon.in/s?k={query}&page={page}"
            driver.get(url)

            cards = driver.find_elements(By.CSS_SELECTOR, "div.puis-card-container")
            print(f"Page {page} -> {len(cards)} product cards found")

            for card in cards:
                html = card.get_attribute("outerHTML")
                path = f"data/{query}_{file_count}.html"
                with open(path, "w", encoding="utf-8") as f:
                    f.write(html)
                file_count += 1

            time.sleep(2)  # small delay so we don't hammer the server
    finally:
        driver.quit()

    print(f"Scraping completed. {file_count} product cards saved to data/")
    return file_count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape Amazon India search results")
    parser.add_argument("query", help="Search term, e.g. laptop, iphone")
    parser.add_argument("--pages", type=int, default=4, help="Number of result pages to scrape")
    args = parser.parse_args()

    scrape(args.query, args.pages)