"""
Parses the raw product-card HTML files saved by scrape_amazon.py into a clean CSV.

Fix vs old version: every field (title, price, rating, ...) is pulled from WITHIN
that specific product's own HTML card, instead of building separate flat lists
(all titles, all prices, all ratings...) and zip()-ing them together. The old
approach silently misaligned rows whenever one product was missing a field
(e.g. a brand-new listing with no rating yet), because the lists ended up with
different lengths.
"""

import csv
import glob
import argparse
from bs4 import BeautifulSoup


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
            continue  # skip cards we couldn't even get a title for (e.g. ads/banners)

        price = price_tag.get_text(strip=True) if price_tag else "N/A"
        mrp = mrp_tag.get_text(strip=True) if mrp_tag else "N/A"
        rating = rating_tag.get_text(strip=True) if rating_tag else "N/A"
        review = review_tag.get_text(strip=True) if review_tag else "N/A"
        link = (
            "https://www.amazon.in" + link_tag["href"]
            if link_tag and link_tag.get("href")
            else "N/A"
        )
        brand = title.split()[0]

        rows.append([sr_no, brand, title, price, mrp, rating, review, link])
        sr_no += 1

    with open(output_csv, "w", newline="", encoding="utf-8") as f:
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