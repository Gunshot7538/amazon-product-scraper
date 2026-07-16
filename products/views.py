import json
import csv
import pandas as pd
from django.conf import settings
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render

CSV_FILE = settings.BASE_DIR / "laptops.csv"


def load_data():
    df = pd.read_csv(CSV_FILE)
    df["Price_num"] = (
        df["Price"].astype(str).str.replace(",", "", regex=False).str.extract(r"(\d+)").astype(float)
    )
    df["Rating_num"] = df["Rating"].astype(str).str.extract(r"([\d.]+)").astype(float)
    return df


def get_filtered_data(request):
    """Applies brand / max_price / search / sort filters from the querystring."""
    df = load_data()

    brand = request.GET.get("brand", "")
    max_price = request.GET.get("max_price", "")
    search = request.GET.get("search", "")
    sort_by = request.GET.get("sort_by", "")

    if brand:
        df = df[df["Brand"].str.lower() == brand.lower()]
    if max_price:
        df = df[df["Price_num"] <= float(max_price)]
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
    df = get_filtered_data(request)
    full_df = load_data()

    # Stats reflect the currently filtered results
    total_products = len(df)
    avg_price = int(df["Price_num"].mean()) if total_products else 0
    top_brand = df["Brand"].mode()[0] if total_products else "N/A"

    # Pagination: 20 products per page
    paginator = Paginator(df.to_dict(orient="records"), 20)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    # Keep filters intact when clicking pagination links
    querystring = request.GET.copy()
    querystring.pop("page", None)

    brands = sorted(full_df["Brand"].dropna().unique())
    chart_data = full_df.groupby("Brand")["Price_num"].mean().round(0).dropna()

    context = {
        "page_obj": page_obj,
        "querystring": querystring.urlencode(),
        "brands": brands,
        "selected_brand": request.GET.get("brand", ""),
        "max_price": request.GET.get("max_price", ""),
        "search": request.GET.get("search", ""),
        "sort_by": request.GET.get("sort_by", ""),
        "total_products": total_products,
        "avg_price": avg_price,
        "top_brand": top_brand,
        "chart_labels_json": json.dumps(list(chart_data.index)),
        "chart_values_json": json.dumps(list(chart_data.values)),
    }
    return render(request, "products/index.html", context)


def export_csv(request):
    """Exports the currently filtered/searched/sorted results as a CSV download."""
    df = get_filtered_data(request)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="filtered_products.csv"'

    writer = csv.writer(response)
    writer.writerow(["Brand", "Title", "Price", "MRP", "Rating", "Reviews", "Link"])
    for _, row in df.iterrows():
        writer.writerow(
            [row["Brand"], row["Title"], row["Price"], row["MRP"], row["Rating"], row["Reviews"], row["Link"]]
        )

    return response