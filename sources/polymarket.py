
from typing import List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
import requests

# Gamma API for markets (public)
BASE = "https://gamma-api.polymarket.com"

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.5, min=0.5, max=4))
def fetch_polymarket() -> List[Dict[str, Any]]:
    url = f"{BASE}/markets"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    data = r.json()
    rows = []
    for m in data:
        # outcomePrices may be a list of floats (probabilities), bestBid/bestAsk provided per market
        outcomes = m.get("outcomes")
        prices = m.get("outcomePrices")
        yes_cents = no_cents = None
        if isinstance(outcomes, list) and isinstance(prices, list) and len(outcomes) == len(prices):
            # Try match YES/NO labeling if present
            pairs = dict(zip(outcomes, prices))
            if "Yes" in pairs and "No" in pairs:
                yes_cents = round(float(pairs["Yes"]) * 100)
                no_cents = round(float(pairs["No"]) * 100)
        # Fallback from bestBid/Ask or lastTradePrice
        best_bid = m.get("bestBid")
        best_ask = m.get("bestAsk")
        last_trade = m.get("lastTradePrice")
        rows.append({
            "platform": "polymarket",
            "id": m.get("id"),
            "title": m.get("question"),
            "url": f"https://polymarket.com/market/{m.get('slug')}",
            "category": m.get("category"),
            "status": "open" if m.get("active") and not m.get("closed") else "closed",
            "end_time": m.get("endDate"),
            "yes_price_cents": yes_cents,
            "no_price_cents": no_cents,
            "last_trade_cents": round(float(last_trade)*100) if isinstance(last_trade, (int,float)) else None,
            "best_bid_cents": round(float(best_bid)*100) if isinstance(best_bid, (int,float)) else None,
            "best_ask_cents": round(float(best_ask)*100) if isinstance(best_ask, (int,float)) else None,
            "volume_24h": m.get("volume24hr"),
            "volume_all": m.get("volumeNum"),
            "extra": {"slug": m.get("slug"), "conditionId": m.get("conditionId")},
        })
    return rows
