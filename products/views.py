import json
import csv
import re
import glob
from pathlib import Path
import pandas as pd
from django.conf import settings
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render

EMPTY_COLUMNS = ["Sr No", "Brand", "Title", "Price", "MRP", "Rating", "Reviews", "Link"]


def get_csv_filename(category: str) -> str:
    """Same naming convention parse_data.py uses: query -> query + 's.csv'"""
    category = (category or "laptop").strip().lower()
    return f"{category}s.csv"


def list_available_categories():
    """Scans the project folder for any *.csv files already scraped, so the
    dashboard can suggest them (e.g. laptops.csv -> 'laptop')."""
    csv_files = glob.glob(str(settings.BASE_DIR / "*.csv"))
    categories = set()
    for f in csv_files:
        name = Path(f).stem  # e.g. "laptops"
        categories.add(name[:-1] if name.endswith("s") else name)
    return sorted(categories)


def load_data(category="laptop"):
    csv_file = settings.BASE_DIR / get_csv_filename(category)

    if not csv_file.exists():
        return pd.DataFrame(columns=EMPTY_COLUMNS + ["Price_num", "Rating_num"])

    df = pd.read_csv(csv_file)
    df["Price_num"] = (
        df["Price"].astype(str).str.replace(",", "", regex=False).str.extract(r"(\d+)").astype(float)
    )
    df["Rating_num"] = df["Rating"].astype(str).str.extract(r"([\d.]+)").astype(float)
    return df


def get_filtered_data(request, category="laptop"):
    df = load_data(category)

    brand = request.GET.get("brand", "")
    max_price = request.GET.get("max_price", "")
    search = request.GET.get("search", "")
    sort_by = request.GET.get("sort_by", "")

    if brand:
        df = df[df["Brand"].str.lower() == brand.lower()]
    if max_price:
        try:
            price_limit = float(max_price)
            if price_limit > 0:
                df = df[df["Price_num"] <= price_limit]
        except ValueError:
            pass
    if search:
        df = df[df["Title"].str.contains(search, case=False, na=False)]

    if sort_by == "price_low":
        df = df.sort_values("Price_num")
    elif sort_by == "price_high":
        df = df.sort_values("Price_num", ascending=False)
    elif sort_by == "rating_high":
        df = df.sort_values("Rating_num", ascending=False)

    return df


def index(request):
    category = (request.GET.get("category", "laptop") or "laptop").strip().lower()
    df = get_filtered_data(request, category)
    full_df = load_data(category)

    data_exists = (settings.BASE_DIR / get_csv_filename(category)).exists()

    total_products = len(df)
    avg_price = int(df["Price_num"].mean()) if total_products and df["Price_num"].notna().any() else 0
    top_brand = df["Brand"].mode()[0] if total_products else "N/A"

    paginator = Paginator(df.to_dict(orient="records"), 20)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    querystring = request.GET.copy()
    querystring.pop("page", None)

    brands = sorted(full_df["Brand"].dropna().unique())
    chart_data = df.groupby("Brand")["Price_num"].mean().round(0).dropna()

    context = {
        "page_obj": page_obj,
        "querystring": querystring.urlencode(),
        "brands": brands,
        "selected_brand": request.GET.get("brand", ""),
        "max_price": request.GET.get("max_price", ""),
        "search": request.GET.get("search", ""),
        "sort_by": request.GET.get("sort_by", ""),
        "category": category,
        "data_exists": data_exists,
        "available_categories": list_available_categories(),
        "total_products": total_products,
        "avg_price": avg_price,
        "top_brand": top_brand,
        "chart_labels_json": json.dumps(list(chart_data.index)),
        "chart_values_json": json.dumps(list(chart_data.values)),
    }
    return render(request, "products/index.html", context)


def export_csv(request):
    category = (request.GET.get("category", "laptop") or "laptop").strip().lower()
    df = get_filtered_data(request, category)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="filtered_products.csv"'
    response.write('\ufeff')

    writer = csv.writer(response)
    writer.writerow(["Brand", "Title", "Price", "MRP", "Rating", "Reviews", "Link"])
    for _, row in df.iterrows():
        writer.writerow(
            [row["Brand"], row["Title"], row["Price"], row["MRP"], row["Rating"], row["Reviews"], row["Link"]]
        )

    return response


# ---------------------------------------------------------------------------
# Recommendation engine (rule-based scoring, not a real AI model) — laptops only
# ---------------------------------------------------------------------------

USE_CASE_KEYWORDS = {
    "gaming": ["gaming", "rtx", "gtx", "ryzen 7", "ryzen 9", "rgb"],
    "coding": ["i7", "i9", "ryzen 7", "ryzen 9", "16gb", "32gb", "core i5"],
    "editing": ["i7", "i9", "rtx", "32gb", "creator", "workstation"],
    "business": ["business", "thin", "light", "professional", "office"],
    "student": ["i3", "i5", "budget", "student"],
    "portable": ["thin", "light", "ultrabook", "portable", "slim"],
    "battery": ["battery", "backup", "long battery"],
    "general": [],
}

USE_CASE_LABELS = {
    "gaming": "gaming",
    "coding": "coding/programming",
    "editing": "video editing/design",
    "business": "business/office work",
    "student": "student/general use",
    "portable": "portability",
    "battery": "battery life",
    "general": "general use",
}


def extract_ram(title: str):
    match = re.search(r"(\d+)\s?GB\s?RAM", str(title), re.IGNORECASE)
    return int(match.group(1)) if match else None


def extract_storage_gb(title: str):
    match = re.search(r"(\d+)\s?(GB|TB)\s?(SSD|HDD)", str(title), re.IGNORECASE)
    if not match:
        return None
    size, unit = int(match.group(1)), match.group(2).upper()
    return size * 1024 if unit == "TB" else size


def score_product(row, use_case, budget, ram_pref, storage_pref, brand_pref, min_rating):
    title = row["Title"]
    price = row["Price_num"]
    rating = row["Rating_num"]
    brand = row["Brand"]

    score = 0
    reasons = []
    title_lower = str(title).lower()

    matched_keywords = [kw for kw in USE_CASE_KEYWORDS.get(use_case, []) if kw in title_lower]
    if matched_keywords:
        score += 10 * len(matched_keywords)
        reasons.append(f"Good fit for {USE_CASE_LABELS.get(use_case, use_case)}")

    if budget and price and not pd.isna(price):
        if price <= budget:
            score += 15
            reasons.append(f"Within your budget of Rs. {int(budget):,}")
        else:
            score -= 20

    ram = extract_ram(title)
    if ram_pref and ram_pref != "any" and ram:
        if (ram_pref == "32" and ram >= 32) or ram == int(ram_pref):
            score += 10
            reasons.append(f"Has {ram}GB RAM as requested")

    storage = extract_storage_gb(title)
    if storage_pref and storage_pref != "any" and storage:
        target_map = {"256": 256, "512": 512, "1024": 1024}
        target = target_map.get(storage_pref)
        if target and storage >= target:
            score += 5
            label = "1TB+" if target == 1024 else f"{target}GB+"
            reasons.append(f"Comes with {label} storage")

    if brand_pref and brand_pref != "any" and str(brand).lower() == brand_pref.lower():
        score += 8
        reasons.append(f"From your preferred brand, {brand}")

    if min_rating and rating and not pd.isna(rating):
        if rating >= min_rating:
            score += 6
            reasons.append(f"Highly rated at {rating}\u2605")

    if not reasons:
        reasons.append("Solid all-round pick based on price and rating")

    return score, reasons


def recommend_form(request):
    full_df = load_data("laptop")
    brands = sorted(full_df["Brand"].dropna().unique())
    return render(request, "products/recommend_form.html", {"brands": brands})


def recommend_result(request):
    use_case = request.GET.get("use_case", "general")
    budget = request.GET.get("budget", "")
    ram_pref = request.GET.get("ram", "any")
    storage_pref = request.GET.get("storage", "any")
    brand_pref = request.GET.get("brand", "any")
    min_rating = request.GET.get("min_rating", "")

    df = load_data("laptop")
    budget_val = float(budget) if budget else None
    min_rating_val = float(min_rating) if min_rating else None

    results = df.apply(
        lambda row: score_product(row, use_case, budget_val, ram_pref, storage_pref, brand_pref, min_rating_val),
        axis=1,
    )
    df["Score"] = [r[0] for r in results]
    df["Reasons"] = [r[1] for r in results]

    top5 = df.sort_values("Score", ascending=False).head(5).to_dict(orient="records")

    return render(request, "products/recommend_result.html", {"top5": top5, "use_case": use_case})