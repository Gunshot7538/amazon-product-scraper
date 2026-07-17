"""
Parses the raw product-card HTML files saved by scrape_amazon.py into a clean CSV.

Fixes in this version:
- Links: sponsored/ad results have long tracking URLs (sspa/click?...). We now
  extract the actual product ASIN from the link and build a clean, short,
  clickable URL instead (https://www.amazon.in/dp/ASIN).
- Encoding: CSV is now written with utf-8-sig (adds a BOM marker) so that
  Excel correctly displays currency symbols like Rs. instead of garbled text.
"""

import csv
import glob
import re
import argparse
import urllib.parse
from bs4 import BeautifulSoup


def clean_link(raw_href: str) -> str:
    """Turns a raw (possibly sponsored/tracking) Amazon href into a clean product URL."""
    if not raw_href:
        return "N/A"

    decoded = urllib.parse.unquote(raw_href)
    asin_match = re.search(r"/dp/([A-Z0-9]{10})", decoded)
    if asin_match:
        return f"https://www.amazon.in/dp/{asin_match.group(1)}"

    # Fallback: just strip query params/tracking junk after the first '?'
    base = raw_href.split("?")[0]
    return "https://www.amazon.in" + base if base.startswith("/") else base


def parse(query: str, output_csv: str = None) -> None:
    output_csv = output_csv or f"{query}s.csv"
    files = sorted(glob.glob(f"data/{query}_*.html"))

    if not files:
        print(f"No files found for query '{query}' in data/. Run scrape_amazon.py first.")
        return

    rows = []
    sr_no = 1

    for path in files:
        with open(path, encoding="utf-8") as f:
            html = f.read()

        card = BeautifulSoup(html, "html.parser")

        title_tag = card.select_one("h2 span")
        price_tag = card.select_one("span.a-price-whole")
        mrp_tag = card.select_one("span.a-price.a-text-price span.a-offscreen")
        rating_tag = card.select_one("span.a-icon-alt")
        review_tag = card.select_one("span.a-size-base.s-underline-text")
        link_tag = card.select_one("a.a-link-normal")

        title = title_tag.get_text(strip=True) if title_tag else None
        if not title:
            continue

        price = price_tag.get_text(strip=True) if price_tag else "N/A"
        mrp = mrp_tag.get_text(strip=True).replace("\u20b9", "Rs. ") if mrp_tag else "N/A"
        rating = rating_tag.get_text(strip=True) if rating_tag else "N/A"
        review = review_tag.get_text(strip=True) if review_tag else "N/A"

        raw_href = link_tag["href"] if link_tag and link_tag.get("href") else None
        link = clean_link(raw_href)

        skip_words = {"certified", "refurbished", "amazon", "new", "renewed", "brand"}
        words = title.split()
        brand = next((w for w in words if w.lower() not in skip_words), words[0])

        rows.append([sr_no, brand, title, price, mrp, rating, review, link])
        sr_no += 1

    # utf-8-sig adds a BOM so Excel renders Rs./currency symbols correctly
    with open(output_csv, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Sr No", "Brand", "Title", "Price", "MRP", "Rating", "Reviews", "Link"])
        writer.writerows(rows)

    print(f"CSV created: {output_csv}")
    print(f"Total products parsed: {sr_no - 1}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parse scraped Amazon HTML cards into CSV")
    parser.add_argument("query", help="Same query used in scrape_amazon.py, e.g. laptop")
    parser.add_argument("--output", help="Output CSV filename")
    args = parser.parse_args()

    parse(args.query, args.output)