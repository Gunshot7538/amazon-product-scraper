from bs4 import BeautifulSoup
import csv

sr_no = 1   # counter start

with open("laptops.csv", "w", newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    # CSV Header
    writer.writerow(["Sr No","Brand","Title","Price","MRP","Discount","Rating","Review","Bought","Link"])
        

    for i in range(0,435):

        path = f"data/laptop_{i}.html"

        try:
            with open(path, encoding="utf-8") as f:
                html = f.read()
        except:
            print("File not found:", path)
            continue

        soup = BeautifulSoup(html, "html.parser")

        titles = soup.select("h2 span")
        prices = soup.select("span.a-price-whole")
        ratings = soup.select("span.a-size-small")
        reviews = soup.select("span.a-size-mini")
        boughts = soup.select("span.a-size-base")
        mrps = soup.select("span.a-price.a-text-price span.a-offscreen")
        discounts = soup.select("span.a-letter-space + span")

        for t, p, r, re, b, m, d in zip(titles, prices, ratings, reviews, boughts, mrps, discounts):

            try:

                title = t.get_text(strip=True)
                brand = title.split()[0]

                price = p.get_text(strip=True)
                mrp = m.get_text(strip=True)
                discount = d.get_text(strip=True)

                rating = r.get_text(strip=True)
                review = re.get_text(strip=True)
                bought = b.get_text(strip=True)

                link_tag = t.find_parent("a")
                link = "https://www.amazon.in" + link_tag["href"]

                writer.writerow([
                    sr_no, brand, title, price, mrp,
                    discount, rating, review, bought, link
                ])

                sr_no += 1   # increment

            except:
                continue

        print("Processed file:", i)

print("CSV file created successfully")
print("Total laptops scraped:", sr_no-1)