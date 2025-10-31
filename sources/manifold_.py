
from typing import List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
import requests

BASE = "https://api.manifold.markets/v0"

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.5, min=0.5, max=4))
def fetch_manifold() -> List[Dict[str, Any]]:
    url = f"{BASE}/markets?limit=500"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    data = r.json()
    rows = []
    for m in data:
        yes_cents = no_cents = None
        if m.get("outcomeType") == "BINARY":
            prob = m.get("probability")
            if prob is not None:
                yes_cents = round(float(prob) * 100)
                no_cents = 100 - yes_cents
        rows.append({
            "platform": "manifold",
            "id": m.get("id"),
            "title": m.get("question"),
            "url": m.get("url"),
            "category": None,
            "status": "resolved" if m.get("isResolved") else ("open" if (not m.get("isResolved")) else None),
            "end_time": m.get("closeTime"),
            "yes_price_cents": yes_cents,
            "no_price_cents": no_cents,
            "last_trade_cents": None,
            "best_bid_cents": None,
            "best_ask_cents": None,
            "volume_24h": m.get("volume24Hours"),
            "volume_all": m.get("volume"),
            "extra": {"mechanism": m.get("mechanism"), "outcomeType": m.get("outcomeType")},
        })
    return rows
