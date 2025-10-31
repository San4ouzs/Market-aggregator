
from typing import List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
import requests

BASE = "https://api.elections.kalshi.com/trade-api/v2"

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.5, min=0.5, max=4))
def fetch_kalshi() -> List[Dict[str, Any]]:
    # List markets (public)
    url = f"{BASE}/markets?status=open&limit=1000"
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    data = r.json().get("markets", [])
    rows = []
    for m in data:
        yes = m.get("yes_price")  # in cents
        no = (100 - yes) if isinstance(yes, (int, float)) else None
        rows.append({
            "platform": "kalshi",
            "id": m.get("ticker"),
            "title": m.get("title"),
            "url": f"https://kalshi.com/markets/{m.get('ticker','').lower()}",
            "category": m.get("category"),
            "status": m.get("status"),
            "end_time": m.get("close_date"),
            "yes_price_cents": yes,
            "no_price_cents": no,
            "last_trade_cents": m.get("last_price"),
            "best_bid_cents": m.get("best_bid"),
            "best_ask_cents": m.get("best_offer"),
            "volume_24h": m.get("volume_24h"),
            "volume_all": m.get("volume"),
            "extra": {"event_ticker": m.get("event_ticker")},
        })
    return rows
