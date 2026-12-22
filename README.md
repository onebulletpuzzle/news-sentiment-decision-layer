# AI Trading News + Sentiment Decision Layer — Prototype

Paper-trading only. This does not connect to a broker, place trades, or use API keys.

## What it proves

Your existing AI keeps producing its normal buy/sell signal. This layer sits after it and re-checks that decision whenever news changes:

1. Scores each story by sentiment, source credibility, relevance, novelty and age.
2. Detects conflicting credible news instead of blindly averaging it away.
3. Adds event risk (earnings, regulation, hacks, macro announcements) and volatility.
4. Returns one auditable action: hold, reduce, exit, paper buy/sell, or pause new trades and tighten the stop.
5. Records exactly which headlines caused the change.

## Run the demonstration

```bash
python3 news_decision_layer.py
```

The demo re-evaluates the same long position under three situations: supportive earnings news, a negative regulatory surprise, and conflicting news.

## To connect it to your real system

Only three inputs are needed from your existing system:

- asset name
- current direction and paper position size
- its current signal from -1 (sell) to +1 (buy)

Then replace the sample `NewsEvent` list with a live news feed. No passwords or API keys should be shared in chat; any future broker/news credentials belong in secure storage.

## Safety rules built in

- News can weaken or veto the base AI, but cannot by itself create a large position.
- Old news decays automatically.
- Low-credibility or irrelevant stories receive little weight.
- Conflicting news raises uncertainty and can pause new trades.
- Every decision includes its reasons and top influencing headlines for later review.
