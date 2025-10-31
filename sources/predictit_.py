
from typing import List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
import requests

BASE = "https://www.predictit.org/api/marketdata"

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.5, min=0.5, max=4))
def fetch_predictit() -> List[Dict[str, Any]]:
    url = f"{BASE}/all/"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    data = r.json()
    rows = []
    for m in data.get("markets", []):
        for c in m.get("contracts", []):
            # Each contract is effectively an outcome market with its own last trade price (0-1)
            last = c.get("lastTradePrice")
            best_buy_yes = c.get("bestBuyYesCost")
            best_buy_no = c.get("bestBuyNoCost")
            rows.append({
                "platform": "predictit",
                "id": f"{m.get('id')}-{c.get('id')}",
                "title": f"{m.get('name')} — {c.get('name')}",
                "url": c.get("url") or m.get("url"),
                "category": m.get("shortName"),
                "status": "open" if not m.get("status") == "Closed" else "closed",
                "end_time": m.get("timeStamp"),
                "yes_price_cents": round(best_buy_yes*100) if isinstance(best_buy_yes, (int,float)) else None,
                "no_price_cents": round(best_buy_no*100) if isinstance(best_buy_no, (int,float)) else None,
                "last_trade_cents": round(last*100) if isinstance(last, (int,float)) else None,
                "best_bid_cents": None,
                "best_ask_cents": None,
                "volume_24h": None,
                "volume_all": m.get("totalSharesTraded"),
                "extra": {"image": m.get("image")},
            })
    return rows
