#!/usr/bin/env python3
"""Retail Pricing & Promotions Analytics, pipeline.

Synthetic, synthetic data with a fixed seed only (no employer data). Stdlib only:
    python3 src/pipeline.py
Outputs: data/warehouse.db, outputs/*.csv|json, charts/*.svg
"""
from __future__ import annotations
import csv, json, random, sqlite3
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
START, END = date(2025, 1, 1), date(2025, 12, 31)

CATEGORIES = {
    "Electronics": (["Headphones", "Smart Speaker", "Tablet", "Webcam"], 129.0, 0.62),
    "Home": (["Air Fryer", "Coffee Maker", "Desk Lamp", "Vacuum"], 89.0, 0.55),
    "Apparel": (["Running Shoes", "Jacket", "Backpack", "Leggings"], 74.0, 0.48),
    "Beauty": (["Serum", "Hair Dryer", "Skincare Set", "Perfume"], 54.0, 0.42),
    "Grocery": (["Coffee Beans", "Protein Bars", "Olive Oil", "Tea Set"], 24.0, 0.68),
}
REGIONS = ["Seattle", "Bellevue", "Redmond", "Kirkland", "Remote-Other"]
CHANNELS = ["Online", "Mobile App", "Store"]
SEGMENTS = ["New", "Returning", "Loyal", "Deal Seeker"]


def build_dimensions(rng: random.Random):
    products, pid = [], 1
    for cat, (names, base, cost_ratio) in CATEGORIES.items():
        for name in names:
            for variant in ("Standard", "Premium"):
                price = round(base * (1.35 if variant == "Premium" else 1.0)
                              * rng.uniform(0.9, 1.15), 2)
                products.append((f"P{pid:03d}", f"{name} {variant}", cat, name,
                                 price, round(price * cost_ratio, 2)))
                pid += 1
    customers = [(f"C{i:04d}", rng.choice(SEGMENTS), rng.choice(REGIONS),
                  (START - timedelta(days=rng.randint(0, 720))).isoformat())
                 for i in range(1, 2501)]
    promos = []
    for i, (name, ptype, disc) in enumerate([
            ("Winter Sale", "Seasonal", 0.20), ("Spring Refresh", "Seasonal", 0.15),
            ("Summer Event", "Seasonal", 0.25), ("Back to School", "Event", 0.18),
            ("Holiday Preview", "Event", 0.22), ("Black Friday", "Event", 0.35),
            ("Loyalty Week", "Loyalty", 0.12), ("Clearance", "Clearance", 0.40)], 1):
        s = START + timedelta(days=(i - 1) * 45)
        promos.append((f"PR{i:02d}", name, ptype, s.isoformat(),
                       (s + timedelta(days=13)).isoformat(), disc))
    dates, d = [], START
    while d <= END:
        dates.append((d.isoformat(), d.year, d.month, d.strftime("%Y-%m"),
                      (d - timedelta(days=d.weekday())).isoformat(),
                      1 if d.weekday() >= 5 else 0))
        d += timedelta(days=1)
    return products, customers, promos, dates


def generate_orders(rng, products, customers, promos):
    """Promotions lift units but compress margin, the trade-off I wanted to measure."""
    promo_by_date = {}
    for pid_, _n, _t, s, e, disc in promos:
        d, end = date.fromisoformat(s), date.fromisoformat(e)
        while d <= end:
            promo_by_date[d] = (pid_, disc)
            d += timedelta(days=1)
    rows, order_no = [], 1
    d = START
    while d <= END:
        seasonal = 1.0 + 0.35 * max(0, (d.month - 9)) / 3  # Q4 lift
        n_orders = int(rng.gauss(95, 14) * seasonal * (1.25 if d.weekday() >= 5 else 1.0))
        promo = promo_by_date.get(d)
        for _ in range(max(20, n_orders)):
            cust = rng.choice(customers)
            channel, region = rng.choice(CHANNELS), cust[2]
            seen = set()
            for _line in range(rng.choices([1, 2, 3], [0.62, 0.28, 0.10])[0]):
                prod = rng.choice(products)
                if prod[0] in seen:
                    continue
                seen.add(prod[0])
                promoted = promo is not None and rng.random() < 0.55
                disc = round(min(0.55, promo[1] * rng.uniform(0.7, 1.15)), 4) if promoted else 0.0
                qty = rng.choices([1, 2, 3, 4],
                                  [0.45, 0.32, 0.16, 0.07] if promoted else [0.68, 0.23, 0.07, 0.02])[0]
                rows.append((f"O{order_no:06d}", d.isoformat(), cust[0], prod[0],
                             promo[0] if promoted else "", qty, prod[4], disc,
                             prod[5], channel, region))
            order_no += 1
        d += timedelta(days=1)
    return rows


def svg_bar_chart(path: Path, title: str, labels, values, fmt="{:,.0f}"):
    w, h, pad, top = 920, 420, 70, 56
    vmax = max(values) * 1.15 or 1
    bw = (w - 2 * pad) / len(values)
    bars = []
    for i, (lab, v) in enumerate(zip(labels, values)):
        bh = (h - top - pad) * v / vmax
        x, y = pad + i * bw + 4, h - pad - bh
        bars.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw-8:.1f}" height="{bh:.1f}" rx="4" fill="#2563eb"/>'
                    f'<text x="{x+bw/2-4:.1f}" y="{y-6:.1f}" text-anchor="middle" font-size="12" fill="#334155">{fmt.format(v)}</text>'
                    f'<text x="{x+bw/2-4:.1f}" y="{h-pad+20:.1f}" text-anchor="middle" font-size="12" fill="#475569">{lab}</text>')
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="Arial,sans-serif">'
        f'<rect width="100%" height="100%" fill="white"/>'
        f'<text x="{pad}" y="32" font-size="20" font-weight="700" fill="#0f172a">{title}</text>'
        + "".join(bars) + "</svg>\n")


def main() -> int:
    rng = random.Random(SEED)
    products, customers, promos, dates = build_dimensions(rng)
    raw = generate_orders(rng, products, customers, promos)
    (ROOT / "data").mkdir(exist_ok=True)
    db = ROOT / "data" / "warehouse.db"
    db.unlink(missing_ok=True)
    con = sqlite3.connect(db)
    con.executescript((ROOT / "sql/schema.sql").read_text())
    con.executemany("INSERT INTO dim_date VALUES (?,?,?,?,?,?)", dates)
    con.executemany("INSERT INTO dim_product VALUES (?,?,?,?,?,?)", products)
    con.executemany("INSERT INTO dim_customer VALUES (?,?,?,?)", customers)
    con.executemany("INSERT INTO dim_promotion VALUES (?,?,?,?,?,?)", promos)
    con.executemany("INSERT INTO raw_order_items VALUES (?,?,?,?,?,?,?,?,?,?,?)", raw)
    con.execute("""
        INSERT INTO fact_order_items
        SELECT order_id, order_date, customer_id, product_id,
               NULLIF(promotion_id,''), channel, region, quantity, list_price,
               discount_pct, ROUND(list_price*(1-discount_pct),2), unit_cost,
               ROUND(quantity*list_price,2),
               ROUND(quantity*list_price*(1-discount_pct),2),
               ROUND(quantity*list_price*discount_pct,2),
               ROUND(quantity*unit_cost,2),
               ROUND(quantity*(list_price*(1-discount_pct)-unit_cost),2),
               CASE WHEN promotion_id <> '' THEN 1 ELSE 0 END
        FROM raw_order_items""")
    con.executescript((ROOT / "sql/kpis.sql").read_text())
    con.commit()

    checks = con.execute((ROOT / "sql/quality_checks.sql").read_text()).fetchall()
    report = [{"check": n, "failures": f, "status": "PASS" if f == 0 else "FAIL"}
              for n, f in checks]
    (ROOT / "outputs").mkdir(exist_ok=True)
    (ROOT / "outputs/quality_report.json").write_text(json.dumps(report, indent=2) + "\n")

    def dump_csv(view, fname):
        cur = con.execute(f"SELECT * FROM {view}")
        cols = [c[0] for c in cur.description]
        rows = cur.fetchall()
        with open(ROOT / "outputs" / fname, "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(cols); w.writerows(rows)
        return cols, rows

    cols, rows = dump_csv("vw_kpi_summary", "kpi_summary.csv")
    summary = dict(zip(cols, rows[0]))
    (ROOT / "outputs/kpi_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    dump_csv("vw_weekly_kpis", "weekly_kpis.csv")
    _c, cat_rows = dump_csv("vw_category_kpis", "category_kpis.csv")
    _c, promo_rows = dump_csv("vw_promo_effectiveness", "promo_effectiveness.csv")
    monthly = con.execute("""
        SELECT d.month_label, ROUND(SUM(f.net_revenue),0), ROUND(100.0*SUM(f.gross_margin)/SUM(f.net_revenue),1)
        FROM fact_order_items f JOIN dim_date d ON d.date_key=f.date_key
        GROUP BY d.month_label ORDER BY d.month_label""").fetchall()
    with open(ROOT / "outputs/monthly_kpis.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["month", "net_revenue", "margin_pct"]); w.writerows(monthly)
    (ROOT / "charts").mkdir(exist_ok=True)
    svg_bar_chart(ROOT / "charts/revenue_by_month.svg",
                  "Net revenue by month (synthetic data)",
                  [r[0][5:] for r in monthly], [r[1] for r in monthly], "${:,.0f}")
    svg_bar_chart(ROOT / "charts/revenue_by_category.svg",
                  "Net revenue by category (synthetic data)",
                  [r[0] for r in cat_rows], [r[3] for r in cat_rows], "${:,.0f}")
    con.close()

    print(f"Raw order lines: {len(raw):,}")
    print("KPI summary:", json.dumps(summary))
    print("Promo effectiveness:", promo_rows)
    failed = [r for r in report if r["status"] == "FAIL"]
    for r in report:
        print(f"  [{r['status']}] {r['check']}: {r['failures']} failures")
    if failed:
        print("QUALITY CHECKS FAILED"); return 1
    print("All quality checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
