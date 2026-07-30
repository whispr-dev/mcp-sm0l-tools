#!/usr/bin/env python3
"""
scrape_save.py — scrape elements from a page and save to CSV.
"""
import argparse, csv, sys, time
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

def scrape(url, selector, timeout=20, max_items=1000):
    r = requests.get(url, timeout=timeout, headers={"User-Agent":"Mozilla/5.0 (Automation-Secrets)"})
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    items = []
    for el in soup.select(selector)[:max_items]:
        text = " ".join(el.get_text(strip=True).split())
        href = el.get("href")
        href = urljoin(url, href) if href else ""
        items.append({"text": text, "href": href})
    return items

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--select", required=True, help="CSS selector like 'a.storylink' or 'h2'")
    ap.add_argument("--out", required=True, help="CSV output path")
    ap.add_argument("--timeout", type=int, default=20)
    args = ap.parse_args()

    rows = scrape(args.url, args.select, timeout=args.timeout)
    if not rows:
        print("No matches found.", file=sys.stderr)
    else:
        print(f"Found {len(rows)} rows")
    # ensure out dir
    import os
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["text","href"])
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {args.out}")

if __name__ == "__main__":
    main()
