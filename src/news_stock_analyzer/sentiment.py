from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(slots=True)
class SentimentScore:
    label: str
    score: float


class HeadlineSentimentAnalyzer:
    """
    Rule-based sentiment scorer for short finance headlines.

    Scores are normalized to [-1, 1].
    """

    POSITIVE_TERMS = {
        "beat",
        "beats",
        "surge",
        "surges",
        "jump",
        "jumps",
        "rally",
        "rallies",
        "record",
        "upgrade",
        "upgrades",
        "growth",
        "profit",
        "profits",
        "gain",
        "gains",
        "bullish",
        "strong",
        "outperform",
        "buy",
    }

    NEGATIVE_TERMS = {
        "miss",
        "misses",
        "drop",
        "drops",
        "fall",
        "falls",
        "slump",
        "slumps",
        "downgrade",
        "downgrades",
        "loss",
        "losses",
        "bearish",
        "weak",
        "sell",
        "lawsuit",
        "probe",
        "fraud",
        "warning",
        "cuts",
    }

    _TOKEN_RE = re.compile(r"[a-zA-Z']+")

    def score(self, headline: str) -> SentimentScore:
        tokens = [token.lower() for token in self._TOKEN_RE.findall(headline)]
        if not tokens:
            return SentimentScore(label="neutral", score=0.0)

        pos_hits = sum(1 for token in tokens if token in self.POSITIVE_TERMS)
        neg_hits = sum(1 for token in tokens if token in self.NEGATIVE_TERMS)
        raw = pos_hits - neg_hits
        score = max(min(raw / max(len(tokens) / 2, 1), 1.0), -1.0)

        if score > 0.1:
            label = "positive"
        elif score < -0.1:
            label = "negative"
        else:
            label = "neutral"

        return SentimentScore(label=label, score=round(score, 4))
