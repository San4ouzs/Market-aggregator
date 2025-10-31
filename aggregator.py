#!/usr/bin/env python3
import argparse, sys, csv, math, time
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd
from tabulate import tabulate

from sources.kalshi import fetch_kalshi
from sources.polymarket import fetch_polymarket
from sources.manifold_ import fetch_manifold
from sources.predictit_ import fetch_predictit
from sources.metaculus_ import fetch_metaculus

PLATFORMS = {
    "kalshi": fetch_kalshi,
    "polymarket": fetch_polymarket,
    "manifold": fetch_manifold,
    "predictit": fetch_predictit,
    "metaculus": fetch_metaculus,
}

def normalize_row(row: Dict[str, Any]) -> Dict[str, Any]:
    # Ensure consistent columns and simple types for CSV
    return {
        "platform": row.get("platform"),
        "id": row.get("id"),
        "title": row.get("title"),
        "url": row.get("url"),
        "category": row.get("category"),
        "status": row.get("status"),
        "end_time": row.get("end_time"),
        "yes_price_cents": row.get("yes_price_cents"),
        "no_price_cents": row.get("no_price_cents"),
        "last_trade_cents": row.get("last_trade_cents"),
        "best_bid_cents": row.get("best_bid_cents"),
        "best_ask_cents": row.get("best_ask_cents"),
        "volume_24h": row.get("volume_24h"),
        "volume_all": row.get("volume_all"),
        "extra": row.get("extra"),
    }

def main():
    ap = argparse.ArgumentParser(description="Aggregate markets from multiple platforms.")
    ap.add_argument("--format", choices=["table", "json"], default="table")
    ap.add_argument("--only", help="Comma-separated platforms: kalshi,polymarket,manifold,predictit,metaculus")
    ap.add_argument("--save", help="Save CSV to given path")
    args = ap.parse_args()

    chosen = [k.strip() for k in args.only.split(",")] if args.only else list(PLATFORMS.keys())

    all_rows: List[Dict[str, Any]] = []
    for name in chosen:
        fn = PLATFORMS.get(name.lower())
        if not fn:
            print(f"Unknown platform '{name}' (valid: {', '.join(PLATFORMS)})", file=sys.stderr)
            continue
        try:
            rows = fn()
            for r in rows:
                all_rows.append(normalize_row(r))
        except Exception as e:
            print(f"[WARN] {name} fetch failed: {e}", file=sys.stderr)

    if not all_rows:
        print("No data returned.", file=sys.stderr)
        sys.exit(1)

    # DataFrame for nice printing / CSV
    df = pd.DataFrame(all_rows)
    # Order columns
    cols = ["platform","id","title","category","status","end_time","yes_price_cents","no_price_cents","last_trade_cents","best_bid_cents","best_ask_cents","volume_24h","volume_all","url","extra"]
    df = df[cols]

    if args.save:
        df.to_csv(args.save, index=False)

    if args.format == "json":
        print(df.to_json(orient="records", lines=False))
    else:
        # Pretty table (truncate title)
        display = df.copy()
        display["title"] = display["title"].astype(str).str.slice(0, 80)
        print(tabulate(display, headers="keys", tablefmt="github", showindex=False))

if __name__ == "__main__":
    main()
