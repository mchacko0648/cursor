from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from statistics import mean

import pandas as pd

from .data_sources import NewsFetcher, StockFetcher
from .sentiment import HeadlineSentimentAnalyzer


@dataclass(slots=True)
class HeadlineAnalysis:
    title: str
    source: str
    published: str
    sentiment_label: str
    sentiment_score: float


@dataclass(slots=True)
class AnalysisResult:
    ticker: str
    avg_sentiment: float
    sentiment_distribution: dict[str, int]
    recent_return_pct: float
    trend_5d_pct: float
    ma_signal: str
    alignment_score: float
    interpretation: str
    top_headlines: list[HeadlineAnalysis]


class NewsStockAnalyzer:
    """Coordinates headline sentiment with stock trend indicators."""

    def __init__(
        self,
        news_fetcher: NewsFetcher | None = None,
        stock_fetcher: StockFetcher | None = None,
        sentiment_analyzer: HeadlineSentimentAnalyzer | None = None,
    ) -> None:
        self.news_fetcher = news_fetcher or NewsFetcher()
        self.stock_fetcher = stock_fetcher or StockFetcher()
        self.sentiment_analyzer = sentiment_analyzer or HeadlineSentimentAnalyzer()

    def analyze(self, ticker: str, lookback_days: int = 7, headline_limit: int = 50) -> AnalysisResult:
        headlines = self.news_fetcher.fetch(ticker=ticker, lookback_days=lookback_days, limit=headline_limit)
        if not headlines:
            raise ValueError("No recent headlines found; try a larger lookback window.")

        history = self.stock_fetcher.fetch_history(ticker=ticker, period_days=max(lookback_days * 4, 30))
        latest = history.iloc[-1]
        recent_return_pct = float(latest["daily_return"] * 100) if pd.notna(latest["daily_return"]) else 0.0
        trend_5d_pct = float(latest["trend_5d"] * 100) if pd.notna(latest["trend_5d"]) else 0.0
        ma_signal = self._moving_average_signal(latest)
        latest_history_date = history.index[-1].to_pydatetime() if hasattr(history.index[-1], "to_pydatetime") else None

        scored = []
        dist = {"positive": 0, "neutral": 0, "negative": 0}
        for item in headlines:
            sentiment = self.sentiment_analyzer.score(item.title)
            dist[sentiment.label] += 1
            scored.append(
                HeadlineAnalysis(
                    title=item.title,
                    source=item.source,
                    published=item.published.isoformat() if item.published else datetime.now(timezone.utc).isoformat(),
                    sentiment_label=sentiment.label,
                    sentiment_score=sentiment.score,
                )
            )

        avg_sentiment = float(mean([item.sentiment_score for item in scored])) if scored else 0.0
        alignment_score = self._alignment(avg_sentiment, trend_5d_pct, scored, latest_history_date)
        interpretation = self._interpret(avg_sentiment, trend_5d_pct, ma_signal, alignment_score)

        return AnalysisResult(
            ticker=ticker.upper(),
            avg_sentiment=round(avg_sentiment, 4),
            sentiment_distribution=dist,
            recent_return_pct=round(recent_return_pct, 2),
            trend_5d_pct=round(trend_5d_pct, 2),
            ma_signal=ma_signal,
            alignment_score=round(alignment_score, 3),
            interpretation=interpretation,
            top_headlines=scored[:10],
        )

    @staticmethod
    def _moving_average_signal(latest_row: pd.Series) -> str:
        ma5 = latest_row.get("ma_5")
        ma20 = latest_row.get("ma_20")
        if pd.isna(ma5) or pd.isna(ma20):
            return "insufficient_data"
        return "bullish" if ma5 >= ma20 else "bearish"

    @staticmethod
    def _alignment(
        avg_sentiment: float,
        trend_5d_pct: float,
        scored_headlines: list[HeadlineAnalysis],
        latest_history_date: datetime | None,
    ) -> float:
        trend_direction = 1 if trend_5d_pct > 0 else (-1 if trend_5d_pct < 0 else 0)
        sentiment_direction = 1 if avg_sentiment > 0.05 else (-1 if avg_sentiment < -0.05 else 0)

        if latest_history_date and scored_headlines:
            fresh_headlines = []
            for item in scored_headlines:
                try:
                    published = datetime.fromisoformat(item.published)
                except ValueError:
                    continue
                if published.replace(tzinfo=None) >= latest_history_date.replace(tzinfo=None):
                    fresh_headlines.append(item.sentiment_score)

            if fresh_headlines:
                fresh_avg = float(mean(fresh_headlines))
                sentiment_direction = 1 if fresh_avg > 0.05 else (-1 if fresh_avg < -0.05 else 0)

        if trend_direction == 0 or sentiment_direction == 0:
            return 0.0
        return 1.0 if trend_direction == sentiment_direction else -1.0

    @staticmethod
    def _interpret(avg_sentiment: float, trend_5d_pct: float, ma_signal: str, alignment_score: float) -> str:
        if alignment_score > 0:
            if avg_sentiment > 0:
                return f"Positive news tone aligns with rising price trend and {ma_signal} moving-average signal."
            return f"Negative news tone aligns with declining price trend and {ma_signal} moving-average signal."

        if alignment_score < 0:
            return (
                "Headline sentiment and recent trend are diverging; this may indicate lagged news impact "
                "or a potential trend reversal."
            )

        return "Signal is mixed or neutral. Use longer windows and additional indicators for conviction."
