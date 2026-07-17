<div align="center">

# 🛒 Amazon Product Scraper & Recommendation Dashboard

Scrapes live Amazon listings → cleans the data → serves it via a Django dashboard with search, filters, CSV export, and a rule-based recommendation engine.

[![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.x-092E20?logo=django)](https://www.djangoproject.com/)
[![Selenium](https://img.shields.io/badge/Selenium-WebDriver-43B02A?logo=selenium)](https://www.selenium.dev/)
[![Render](https://img.shields.io/badge/Deployed-Render-46E3B7?logo=render)](https://amazon-product-scraper-x3pd.onrender.com)

[🌐 Live Demo](https://amazon-product-scraper-x3pd.onrender.com) &nbsp;•&nbsp; [📦 Source](https://github.com/Gunshot7538/amazon-product-scraper)

</div>

---

## 📸 Preview

| Dashboard | Recommendation Wizard |
|---|---|
| ![dashboard](docs/screenshots/dashboard_1.PNG) | ![wizard](docs/screenshots/Ai_pick_1.PNG) |

<details>
<summary>More screenshots</summary>

| | |
|---|---|
| ![dashboard 2](docs/screenshots/dashboard_2.PNG) | ![ai pick 2](docs/screenshots/Ai_pick_2.PNG) |

</details>

---

## ✨ Features

- 🕷️ **Live scraping** — Selenium + BeautifulSoup4, works for any Amazon category
- 📊 **Interactive dashboard** — search, filter, sort, paginate
- 🤖 **Recommendation engine** — scores products on budget/specs/brand, returns top 5 with reasons (no external AI, fully explainable)
- 📤 **CSV export** + 📈 **live price charts** (Chart.js)
- ☁️ **Deployed** on Render with Gunicorn + WhiteNoise

---

## 🛠️ Tech Stack

`Python` `Selenium` `BeautifulSoup4` `Django` `Pandas` `Bootstrap 5` `Chart.js`

---

## ⚙️ Run Locally

```bash
git clone https://github.com/Gunshot7538/amazon-product-scraper.git
cd amazon-product-scraper
pip install -r requirements.txt

python scrape_amazon.py laptop --pages 4
python parse_data.py laptop

python manage.py migrate
python manage.py runserver
```

---

## 🚧 Note

Deployed version uses pre-scraped CSV data (live scraping is local-only — cloud IPs get blocked by Amazon fast).