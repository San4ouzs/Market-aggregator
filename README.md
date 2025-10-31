# Market Aggregator

Fetches live lists of events/markets from multiple prediction platforms and prints a unified table (or JSON).

Supported sources (no auth needed for read-only endpoints):
- **Kalshi** (public market data v2)
- **Polymarket** (Gamma API)
- **Manifold Markets** (public API v0)
- **PredictIt**
- **Metaculus** (public API)

## Quick start

```bash
# 1) Create venv (optional) and install deps
python -m venv .venv && . .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2) Run
python aggregator.py --format table              # pretty table in console
python aggregator.py --format json               # raw JSON
python aggregator.py --save markets.csv          # also save CSV
python aggregator.py --only kalshi,polymarket    # filter by platforms
```

## Notes
- Some platforms expose *probabilities* instead of explicit YES/NO prices; we convert to implied cents when possible.
- Network issues or transient rate limits are retried automatically.
