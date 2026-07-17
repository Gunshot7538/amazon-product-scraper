# 🛒 Amazon Product Scraper & Recommendation Dashboard

A full-stack data pipeline that scrapes live product listings from Amazon, cleans and structures the data, and serves it through an interactive Django dashboard — complete with search, filtering, sorting, CSV export, and a rule-based AI-style recommendation engine that ranks products against user preferences.

**🔗 Live Demo:** [amazon-product-scraper-x3pd.onrender.com](https://amazon-product-scraper-x3pd.onrender.com)
**📦 Source Code:** [github.com/Gunshot7538/amazon-product-scraper](https://github.com/Gunshot7538/amazon-product-scraper)

---

## 📸 Preview

> *(Add 2–3 screenshots here — dashboard view, recommendation wizard, and results page. This is the single biggest thing that makes a README look professional.)*

---

## ✨ Features

- **🕷️ Automated Web Scraping** — Uses Selenium to render live Amazon search results and BeautifulSoup4 to parse product cards, extracting title, price, MRP, rating, reviews, and a clean product link (with sponsored/tracking URLs resolved to their real ASIN).
- **📊 Interactive Dashboard** — Search by keyword, filter by brand or max price, sort by price/rating, and paginate through hundreds of results — all without a page reload feel.
- **🗂️ Dynamic Categories** — Not limited to laptops. Scrape *any* product category (mobiles, headphones, furniture, apparel — anything Amazon sells) and the dashboard automatically detects and serves it.
- **🤖 AI-Style Recommendation Engine** — A guided wizard asks about use-case, budget, RAM/storage preference, brand, and minimum rating, then scores every product using a transparent rule-based algorithm and returns the top 5 picks with plain-English reasons for each recommendation.
- **📤 CSV Export** — Download the currently filtered result set as a clean, Excel-friendly CSV (proper UTF-8 encoding, no broken currency symbols).
- **📈 Live Charts** — Brand-wise average price visualized with Chart.js, updating dynamically with your filters.
- **☁️ Deployed & Production-Ready** — Runs on Render with Gunicorn + WhiteNoise for static file serving.

---

## 🧠 How the Recommendation Engine Works

This is **not** a call to an external AI API — it's a custom scoring algorithm, which keeps it fast, free, and fully explainable:

1. Each product's title is scanned for use-case keywords (e.g. `"gaming"`, `"RTX"`, `"RGB"` for a gaming laptop).
2. RAM and storage are extracted from the title using regex and matched against your stated preference.
3. Price is checked against your budget (over-budget items are penalized).
4. Brand match and minimum rating add further points.
5. All products are ranked by total score, and the top 5 are returned along with the specific reasons they scored well — so the recommendation is transparent, not a black box.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Scraping | Python, Selenium, BeautifulSoup4 |
| Backend | Django, Pandas |
| Frontend | HTML, Bootstrap 5, Chart.js |
| Deployment | Render, Gunicorn, WhiteNoise |

---

## 📂 Project Structure

```
amazon-product-scraper/
├── dashboard_project/       # Django project settings & URLs
├── products/                 # Main app: views, urls, templates
│   └── templates/products/
│       ├── index.html         # Main dashboard
│       ├── recommend_form.html  # Recommendation wizard
│       └── recommend_result.html # Top 5 results
├── data/                      # Raw scraped HTML (gitignored)
├── scrape_amazon.py            # Scraper — takes any category as input
├── parse_data.py                # Parses raw HTML into clean CSV
├── manage.py
├── requirements.txt
└── Procfile
```

---

## ⚙️ Setup & Usage

### 1. Clone and install dependencies
```bash
git clone https://github.com/Gunshot7538/amazon-product-scraper.git
cd amazon-product-scraper
python -m venv venv
venv\Scripts\activate      # Windows
pip install -r requirements.txt
```

### 2. Scrape a category
```bash
python scrape_amazon.py laptop --pages 4
python parse_data.py laptop
```
This works for **any** category — try `python scrape_amazon.py mobile --pages 2` too.

### 3. Run the dashboard locally
```bash
python manage.py migrate
python manage.py runserver
```
Visit `http://127.0.0.1:8000`

---

## 🚧 Known Limitations

- Scraping only runs locally/on-demand — the deployed dashboard serves pre-scraped CSV data rather than live-scraping in production (cloud IPs get blocked quickly by Amazon, and headless Chrome is heavy on free hosting tiers).
- Amazon's HTML structure can change over time, which may require selector updates in `parse_data.py`.
- Recommendation engine is rule-based, not a machine-learning model — accuracy depends on how well product titles describe their specs.

---

## 📄 License

This project is for educational and portfolio purposes.