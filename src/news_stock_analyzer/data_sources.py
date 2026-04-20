from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable
from urllib.parse import quote_plus

import feedparser
import pandas as pd
import yfinance as yf


@dataclass(slots=True)
class NewsHeadline:
    title: str
    published: datetime | None
    source: str


class NewsFetcher:
    """Fetches recent headlines from RSS feeds."""

    def __init__(self, feeds: Iterable[str] | None = None) -> None:
        self.feeds = list(
            feeds
            or [
                "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en",
                "https://www.marketwatch.com/rss/topstories",
            ]
        )

    def fetch(self, ticker: str, lookback_days: int = 7, limit: int = 50) -> list[NewsHeadline]:
        min_date = datetime.now(timezone.utc) - timedelta(days=lookback_days)
        headlines: list[NewsHeadline] = []
        query = quote_plus(f"{ticker.upper()} stock")

        for template in self.feeds:
            feed_url = template.format(ticker=ticker.upper(), query=query)
            parsed = feedparser.parse(feed_url)
            source = parsed.feed.get("title", feed_url)

            for entry in parsed.entries:
                title = str(entry.get("title", "")).strip()
                if not title:
                    continue

                published = self._extract_published(entry)
                if published and published < min_date:
                    continue

                headlines.append(NewsHeadline(title=title, published=published, source=source))

        deduped = self._dedupe(headlines)
        return deduped[:limit]

    @staticmethod
    def _extract_published(entry: object) -> datetime | None:
        published_tuple = getattr(entry, "published_parsed", None)
        if published_tuple is None:
            return None

        try:
            # tm_gmtoff may not exist depending on platform; normalize to UTC.
            return datetime(
                year=published_tuple.tm_year,
                month=published_tuple.tm_mon,
                day=published_tuple.tm_mday,
                hour=published_tuple.tm_hour,
                minute=published_tuple.tm_min,
                second=published_tuple.tm_sec,
                tzinfo=timezone.utc,
            )
        except (AttributeError, ValueError):
            return None

    @staticmethod
    def _dedupe(headlines: list[NewsHeadline]) -> list[NewsHeadline]:
        seen: set[str] = set()
        ordered: list[NewsHeadline] = []
        for item in headlines:
            key = item.title.lower()
            if key in seen:
                continue
            seen.add(key)
            ordered.append(item)
        return ordered


class StockFetcher:
    """Fetches historical OHLCV prices and computes returns."""

    def fetch_history(self, ticker: str, period_days: int = 30) -> pd.DataFrame:
        period = f"{max(period_days, 5)}d"
        history = yf.Ticker(ticker).history(period=period, interval="1d", auto_adjust=True)

        if history.empty:
            raise ValueError(f"No price history found for ticker '{ticker}'.")

        history = history.copy()
        history.index = pd.to_datetime(history.index)
        if getattr(history.index, "tz", None) is not None:
            history.index = history.index.tz_convert(None)
        history["daily_return"] = history["Close"].pct_change()
        history["trend_5d"] = history["Close"].pct_change(periods=5)
        history["ma_5"] = history["Close"].rolling(window=5).mean()
        history["ma_20"] = history["Close"].rolling(window=20).mean()
        return history
