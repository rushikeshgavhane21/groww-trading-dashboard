# Groww Trading Intelligence (v2.0 foundation)

A private, cloud-deployable dashboard foundation for Groww-connected market research.

## Current scope
- Editable risk configuration with server-side persistence.
- Dynamic position-risk and reward/risk calculations.
- A clear **NO TRADE** result when market data is absent or stale.
- Paper mode by default. Manual/Auto are display modes only in this foundation; no live order endpoint is implemented.
- Responsive dashboard for desktop and mobile.

## Default profile
- Capital: INR 5,000
- Daily loss limit: INR 200
- Daily profit target: INR 200
- Risk per trade: 1% (INR 50)
- Maximum entries/day: 2
- Style: balanced
- Maximum open positions: 1
- No averaging down

## Run locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.app:app --host 127.0.0.1 --port 8765
```
Open http://127.0.0.1:8765

## Safety and data limitations
This repository does not yet contain a verified live NSE cash/F&O scanner or Groww order placement. Recommendations must not be fabricated. The API currently returns NO TRADE until verified market data and a tested strategy adapter are connected. Paper mode is the default. Do not put API keys in Git; configure secrets as server environment variables after the app is secured.

Trading involves risk. Stops can slip and losses can exceed planned risk. This software does not guarantee profits or prevent losses.
