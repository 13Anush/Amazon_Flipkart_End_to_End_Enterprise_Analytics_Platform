"""
SalesVision 360 – End-to-End Data Scraper + Dataset Generator

This script:
1. Scrapes Amazon & Flipkart products.
2. Saves raw data in TXT.
3. Converts to CSV.
4. Generates synthetic sales transactions with 40–60 rich features.
"""

import json, time, random, re, urllib.parse, uuid, datetime
from pathlib import Path
import pandas as pd
import numpy as np
from dateutil.relativedelta import relativedelta
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe")
    ...


# ============================
# CONFIGURATION
# ============================
RAW_TXT = "data/sales_raw.txt"
PRODUCT_CSV = "data/products_catalog.csv"
SALES_CSV = "data/sales_transactions.csv"
Path("data").mkdir(exist_ok=True)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Safari/605.1.15",
]

# ============================
# UTILS
# ============================
def safe_text(el):
    return el.inner_text().strip() if el else None

def extract_json_ld(page):
    tag = page.query_selector('script[type="application/ld+json"]')
    if not tag: return None
    try:
        return json.loads(tag.inner_text())
    except:
        return None

# ============================
# AMAZON SCRAPER
# ============================
def extract_amazon(page, url):
    data = {"source": "amazon", "url": url}
    data["title"] = safe_text(page.query_selector("#productTitle"))
    price = safe_text(page.query_selector("#priceblock_ourprice")) or \
            safe_text(page.query_selector("#priceblock_dealprice")) or \
            safe_text(page.query_selector('span.a-price > span.a-offscreen'))
    data["price_raw"] = price
    data["rating"] = safe_text(page.query_selector("span.a-icon-alt"))
    data["review_count"] = safe_text(page.query_selector("#acrCustomerReviewText"))
    data["availability"] = safe_text(page.query_selector("#availability"))
    bullets = [li.inner_text().strip() for li in page.query_selector_all("#feature-bullets ul li")]
    data["bullets"] = bullets
    m = re.search(r"/dp/([A-Z0-9]{10})", url)
    data["asin"] = m.group(1) if m else None
    jl = extract_json_ld(page)
    if jl: data["json_ld"] = jl
    return data

# ============================
# FLIPKART SCRAPER
# ============================
def extract_flipkart(page, url):
    data = {"source": "flipkart", "url": url}
    data["title"] = safe_text(page.query_selector("span.B_NuCI")) or safe_text(page.query_selector("span._35KyD6"))
    data["price_raw"] = safe_text(page.query_selector("div._30jeq3._16Jk6d")) or safe_text(page.query_selector("div._30jeq3"))
    data["rating"] = safe_text(page.query_selector("div._3LWZlK"))
    data["review_count"] = safe_text(page.query_selector("span._2_R_DZ"))
    bullets = [li.inner_text().strip() for li in page.query_selector_all("div._2418kt ul li")]
    data["bullets"] = bullets
    jl = extract_json_ld(page)
    if jl: data["json_ld"] = jl
    return data

# ============================
# LINK EXTRACTOR
# ============================
def get_product_links_from_search(page, domain, max_links=30):
    hrefs = set()
    anchors = page.query_selector_all("a")
    for a in anchors:
        href = a.get_attribute("href") or ""
        if not href: continue
        if "amazon" in domain and "/dp/" in href:
            full = urllib.parse.urljoin(domain, href)
            hrefs.add(full.split("?")[0])
        elif "flipkart" in domain and ("/p/" in href or "/itm/" in href):
            full = urllib.parse.urljoin(domain, href)
            hrefs.add(full.split("?")[0])
    return list(hrefs)[:max_links]

# ============================
# MAIN SCRAPER FUNCTION
# ============================
def scrape_site(domain_search_template, domain, keyword, pages=2, per_page_links=10):
    print(f"🔍 Starting scrape for {domain} | Keyword: {keyword}")
    with open(RAW_TXT, "a", encoding="utf-8") as fout:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe", headless=True)
            context = browser.new_context(user_agent=random.choice(USER_AGENTS))
            page = context.new_page()

            for pg in range(1, pages+1):
                search_url = domain_search_template.format(q=urllib.parse.quote_plus(keyword), page=pg)
                print(f"→ Loading search page: {search_url}")
                page.goto(search_url, timeout=60000)
                time.sleep(random.uniform(3, 8))
                product_links = get_product_links_from_search(page, domain, max_links=per_page_links)
                print(f"Found {len(product_links)} products on page {pg}")
                for link in product_links:
                    try:
                        page.goto(link, timeout=60000)
                        time.sleep(random.uniform(3, 8))
                        item = extract_amazon(page, link) if "amazon" in domain else extract_flipkart(page, link)
                        item["_scrape_ts"] = time.strftime("%Y-%m-%d %H:%M:%S")
                        fout.write(json.dumps(item, ensure_ascii=False) + "\n")
                    except Exception as e:
                        print("Error:", e)
                time.sleep(random.uniform(3, 8))
            browser.close()

# ============================
# TXT → CSV CONVERSION
# ============================
def txt_to_csv(txt_path=RAW_TXT, csv_path=PRODUCT_CSV):
    lines = []
    with open(txt_path, "r", encoding="utf-8") as f:
        for l in f:
            try:
                lines.append(json.loads(l))
            except: continue
    df = pd.json_normalize(lines)
    df.to_csv(csv_path, index=False)
    print(f"✅ Saved cleaned product catalog → {csv_path} ({df.shape})")
    return df

# ============================
# SYNTHETIC TRANSACTION GENERATOR
# ============================
def parse_price(p):
    if pd.isna(p): return None
    s = str(p)
    num = ''.join(ch for ch in s if ch.isdigit() or ch=='.')
    try: return float(num)
    except: return None

def generate_transactions(product_df, n_transactions=20000, out_csv=SALES_CSV):
    product_df["unit_price"] = product_df["price_raw"].apply(parse_price).fillna(0.0)

    NUM_CUSTOMERS = 5000
    customer_ids = [f"CUST{str(i).zfill(6)}" for i in range(1, NUM_CUSTOMERS+1)]
    customer_segments = ["Budget", "Value", "Premium", "Occasional", "Loyal"]
    payment_modes = ["Credit Card", "Debit Card", "UPI", "NetBanking", "COD", "Wallet"]
    sales_channels = ["web", "app", "store", "marketplace"]
    regions = ["Maharashtra","Karnataka","Delhi","Tamil Nadu","Gujarat","Rajasthan","UP","West Bengal","Telangana"]

    def random_date(days_back=730):
        days = random.randint(0, days_back)
        base = datetime.datetime.now() - datetime.timedelta(days=days)
        base = base.replace(hour=random.randint(0,23), minute=random.randint(0,59))
        return base

    out_rows = []
    for _ in range(n_transactions):
        prod = product_df.sample(1).iloc[0]
        qty = np.random.choice([1,1,2,3,4], p=[0.5,0.25,0.15,0.07,0.03])
        unit_price = float(prod.get("unit_price", 0.0))
        discount_pct = round(random.uniform(0, 30), 2)
        coupon_value = round(random.uniform(0, unit_price*0.2), 2) if random.random() < 0.1 else 0.0
        order_date = random_date(365)
        shipping_days = max(1, int(np.random.normal(4, 2)))
        revenue = round(unit_price * qty * (1 - discount_pct/100) - coupon_value, 2)
        cost = round(unit_price * qty * random.uniform(0.55, 0.9), 2)
        profit_margin = round((revenue - cost)/revenue if revenue>0 else 0, 4)
        is_returned = random.random() < 0.03
        loyalty = random.random() < 0.3

        row = {
            "order_id": str(uuid.uuid4()),
            "order_datetime": order_date.strftime("%Y-%m-%d %H:%M:%S"),
            "shipping_datetime": (order_date + datetime.timedelta(days=shipping_days)).strftime("%Y-%m-%d %H:%M:%S"),
            "customer_id": random.choice(customer_ids),
            "customer_segment": random.choice(customer_segments),
            "region": random.choice(regions),
            "payment_mode": random.choice(payment_modes),
            "sales_channel": random.choice(sales_channels),
            "product_title": prod.get("title"),
            "source_marketplace": prod.get("source"),
            "quantity": qty,
            "unit_price": unit_price,
            "discount_pct": discount_pct,
            "coupon_value": coupon_value,
            "revenue": revenue,
            "cost": cost,
            "profit_margin": profit_margin,
            "rating_on_product_page": prod.get("rating"),
            "num_reviews": prod.get("review_count"),
            "is_returned": is_returned,
            "is_first_time_buyer": random.random() < 0.35,
            "promo_channel": random.choice(["Organic","Email","Social","Affiliate","Search"]),
            "device": random.choice(["Android","iOS","Desktop","Mobile Web"]),
            "session_seconds": int(abs(np.random.normal(300, 180))),
            "loyalty_member": loyalty,
            "loyalty_points_earned": int(revenue//10) if loyalty else 0,
            "shipping_days": shipping_days,
            "return_reason": random.choice(["NA","Defective","Size Issue","Not Liked"]),
            "_scrape_ts": prod.get("_scrape_ts"),
            "url": prod.get("url"),
        }
        out_rows.append(row)

    df_out = pd.DataFrame(out_rows)
    df_out.to_csv(out_csv, index=False)
    print(f"✅ Saved synthetic transactions → {out_csv} ({df_out.shape})")
    return df_out

# ============================
# MAIN WORKFLOW
# ============================
if __name__ == "__main__":
    # Step 1 – Scrape
    amazon_template = "https://www.amazon.in/s?k={q}&page={page}"
    flipkart_template = "https://www.flipkart.com/search?q={q}&page={page}"

    # You can adjust keywords and page count for larger dataset
    keywords = ["smartphone", "laptop", "headphones", "watch", "printer"]

    for kw in keywords:
        scrape_site(amazon_template, "https://www.amazon.in", kw, pages=2, per_page_links=15)
        scrape_site(flipkart_template, "https://www.flipkart.com", kw, pages=2, per_page_links=15)

    # Step 2 – Convert raw TXT → CSV
    products_df = txt_to_csv(RAW_TXT, PRODUCT_CSV)

    # Step 3 – Generate large transaction dataset (adjust n_transactions for size)
    generate_transactions(products_df, n_transactions=54321, out_csv=SALES_CSV)

    print("\n✅ Pipeline complete! Files generated:")
    print(f" - Raw scraped data: {RAW_TXT}")
    print(f" - Product catalog: {PRODUCT_CSV}")
    print(f" - Transactions dataset: {SALES_CSV}")

