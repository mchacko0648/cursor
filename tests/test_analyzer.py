from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pandas as pd

from news_stock_analyzer.analyzer import NewsStockAnalyzer
from news_stock_analyzer.data_sources import NewsHeadline


class StubNewsFetcher:
    def fetch(self, ticker: str, lookback_days: int = 7, limit: int = 50) -> list[NewsHeadline]:
        now = datetime.now(timezone.utc)
        return [
            NewsHeadline(
                title="Acme beats expectations and shares rally",
                published=now - timedelta(hours=4),
                source="Stub News",
            ),
            NewsHeadline(
                title="Acme unveils roadmap for next quarter",
                published=now - timedelta(hours=2),
                source="Stub News",
            ),
            NewsHeadline(
                title="Analysts upgrade Acme after strong guidance",
                published=now - timedelta(hours=1),
                source="Stub News",
            ),
        ][:limit]


class StubStockFetcher:
    def fetch_history(self, ticker: str, period_days: int = 30) -> pd.DataFrame:
        index = pd.date_range(end=datetime.now(), periods=30, freq="D")
        close = pd.Series(range(100, 130), index=index, dtype=float)
        frame = pd.DataFrame({"Close": close}, index=index)
        frame["daily_return"] = frame["Close"].pct_change()
        frame["trend_5d"] = frame["Close"].pct_change(periods=5)
        frame["ma_5"] = frame["Close"].rolling(window=5).mean()
        frame["ma_20"] = frame["Close"].rolling(window=20).mean()
        return frame


def test_analyze_returns_alignment_details() -> None:
    analyzer = NewsStockAnalyzer(news_fetcher=StubNewsFetcher(), stock_fetcher=StubStockFetcher())
    result = analyzer.analyze("ACME", lookback_days=7, headline_limit=10)

    assert result.ticker == "ACME"
    assert result.sentiment_distribution["positive"] >= 1
    assert result.trend_5d_pct > 0
    assert result.ma_signal == "bullish"
    assert result.alignment_score in {-1.0, 0.0, 1.0}
    assert len(result.top_headlines) == 3
