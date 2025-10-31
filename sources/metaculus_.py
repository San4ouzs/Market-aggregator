
from typing import List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
import requests

# Metaculus API v2 (public questions list). We keep it conservative and only fetch a page.
BASE = "https://www.metaculus.com/api2"

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.5, min=0.5, max=4))
def fetch_metaculus() -> List[Dict[str, Any]]:
    # List questions (first page, open only)
    url = f"{BASE}/questions/?limit=100&status=open"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    data = r.json()
    rows = []
    for q in data.get("results", []):
        community = q.get("community_prediction", {})
        # Extract probability (binary questions)
        p = None
        if isinstance(community, dict):
            p = community.get("q2")
            if p is None:
                p = community.get("median")
        yes_cents = round(float(p)*100) if isinstance(p, (int,float)) else None
        rows.append({
            "platform": "metaculus",
            "id": q.get("id"),
            "title": q.get("title"),
            "url": f"https://www.metaculus.com/questions/{q.get('id')}/",
            "category": q.get("category"),
            "status": q.get("status"),
            "end_time": q.get("close_time"),
            "yes_price_cents": yes_cents,
            "no_price_cents": (100-yes_cents) if isinstance(yes_cents, int) else None,
            "last_trade_cents": None,
            "best_bid_cents": None,
            "best_ask_cents": None,
            "volume_24h": None,
            "volume_all": None,
            "extra": {"type": q.get("type")},
        })
    return rows
