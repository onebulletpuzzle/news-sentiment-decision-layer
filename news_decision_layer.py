#!/usr/bin/env python3
"""Paper-trading news/sentiment decision layer prototype.

It does not place trades. It takes an existing strategy signal plus news
events and returns an adjusted paper-trading decision with an audit trail.
Replace the sample events with a real news feed and the base signal with the
output from the existing AI trading system.
"""

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json
import math


@dataclass
class NewsEvent:
    asset: str
    headline: str
    sentiment: float       # -1 bearish .. +1 bullish
    credibility: float     # 0..1 source reliability
    relevance: float       # 0..1 direct relevance to the asset
    novelty: float         # 0..1 how new / not already priced in
    age_minutes: float
    event_risk: float = 0.0  # 0..1 earnings/regulation/hack/macro danger


@dataclass
class Position:
    asset: str
    direction: str         # LONG, SHORT, FLAT
    size_pct: float        # paper position size, percent of test capital
    base_signal: float     # -1 sell .. +1 buy from existing AI


def event_weight(e: NewsEvent) -> float:
    """Recent, credible, relevant, novel news matters most."""
    recency = math.exp(-max(e.age_minutes, 0) / 180.0)  # 3-hour half-life-ish decay
    return e.credibility * e.relevance * e.novelty * recency


def decide(position: Position, events: list[NewsEvent], volatility: float) -> dict:
    relevant = [e for e in events if e.asset == position.asset]
    weights = [event_weight(e) for e in relevant]
    total_weight = sum(weights)

    if total_weight:
        news_score = sum(e.sentiment * w for e, w in zip(relevant, weights)) / total_weight
        # Disagreement among credible stories is itself a risk signal.
        variance = sum(w * (e.sentiment - news_score) ** 2 for e, w in zip(relevant, weights)) / total_weight
        conflict = min(1.0, math.sqrt(variance))
        event_risk = max((e.event_risk * event_weight(e) for e in relevant), default=0.0)
    else:
        news_score, conflict, event_risk = 0.0, 0.0, 0.0

    # Existing AI remains primary; news can confirm, weaken, or veto it.
    combined = 0.65 * position.base_signal + 0.35 * news_score
    uncertainty = min(1.0, 0.45 * conflict + 0.35 * event_risk + 0.20 * max(0.0, min(1.0, volatility)))

    reasons = []
    if uncertainty >= 0.62:
        action = "PAUSE_NEW_TRADES_AND_TIGHTEN_STOP"
        target_size = position.size_pct * 0.5
        reasons.append("High uncertainty from conflicting news, event risk, or volatility")
    elif position.direction == "LONG" and combined <= -0.35:
        action = "EXIT_LONG"
        target_size = 0.0
        reasons.append("Combined signal turned strongly bearish")
    elif position.direction == "SHORT" and combined >= 0.35:
        action = "EXIT_SHORT"
        target_size = 0.0
        reasons.append("Combined signal turned strongly bullish")
    elif position.direction != "FLAT" and abs(combined) < 0.18:
        action = "REDUCE_POSITION"
        target_size = position.size_pct * 0.5
        reasons.append("Original edge weakened after news update")
    elif position.direction == "FLAT" and combined >= 0.45 and uncertainty < 0.45:
        action = "PAPER_BUY"
        target_size = min(5.0, 2.0 + 4.0 * combined)
        reasons.append("Base AI and news agree bullish with acceptable uncertainty")
    elif position.direction == "FLAT" and combined <= -0.45 and uncertainty < 0.45:
        action = "PAPER_SELL_OR_SHORT"
        target_size = min(5.0, 2.0 + 4.0 * abs(combined))
        reasons.append("Base AI and news agree bearish with acceptable uncertainty")
    else:
        action = "HOLD"
        target_size = position.size_pct
        reasons.append("No news update strong enough to change the decision")

    ranked = sorted(relevant, key=event_weight, reverse=True)
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "PAPER_ONLY",
        "asset": position.asset,
        "previous_direction": position.direction,
        "base_signal": round(position.base_signal, 3),
        "news_score": round(news_score, 3),
        "combined_signal": round(combined, 3),
        "conflict": round(conflict, 3),
        "event_risk": round(event_risk, 3),
        "uncertainty": round(uncertainty, 3),
        "action": action,
        "target_size_pct": round(target_size, 2),
        "reasons": reasons,
        "top_news": [
            {"headline": e.headline, "sentiment": e.sentiment, "weight": round(event_weight(e), 3)}
            for e in ranked[:3]
        ],
    }


if __name__ == "__main__":
    # Demonstration only: the same long position is re-evaluated as news changes.
    position = Position(asset="EXAMPLE", direction="LONG", size_pct=4.0, base_signal=0.62)
    scenarios = {
        "1_supportive_news": [NewsEvent("EXAMPLE", "Company beats earnings and raises guidance", 0.85, 0.95, 1.0, 0.9, 12, 0.25)],
        "2_negative_surprise": [NewsEvent("EXAMPLE", "Regulator opens investigation into core product", -0.95, 0.96, 1.0, 1.0, 8, 0.9)],
        "3_conflicting_news": [
            NewsEvent("EXAMPLE", "Analyst upgrades stock", 0.75, 0.8, 0.9, 0.7, 20, 0.2),
            NewsEvent("EXAMPLE", "Major customer reportedly cancels contract", -0.9, 0.85, 1.0, 0.9, 15, 0.8),
        ],
    }
    for name, events in scenarios.items():
        print(name)
        print(json.dumps(decide(position, events, volatility=0.45), indent=2))
