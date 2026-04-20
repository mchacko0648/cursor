from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from .analyzer import NewsStockAnalyzer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="news-stock-analyzer",
        description="Analyze stock trend signals using recent news headlines.",
    )
    parser.add_argument("ticker", help="Ticker symbol, e.g. AAPL")
    parser.add_argument(
        "--lookback-days",
        type=int,
        default=7,
        help="How many days of headlines to inspect (default: 7).",
    )
    parser.add_argument(
        "--headline-limit",
        type=int,
        default=50,
        help="Maximum number of headlines to score (default: 50).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON output.",
    )
    return parser


def _render_text(result: dict) -> str:
    lines = [
        f"Ticker: {result['ticker']}",
        f"Average sentiment: {result['avg_sentiment']}",
        f"Sentiment distribution: {result['sentiment_distribution']}",
        f"Daily return (%): {result['recent_return_pct']}",
        f"5-day trend (%): {result['trend_5d_pct']}",
        f"Moving-average signal: {result['ma_signal']}",
        f"Alignment score: {result['alignment_score']}",
        f"Interpretation: {result['interpretation']}",
        "",
        "Top headlines:",
    ]
    for idx, item in enumerate(result["top_headlines"], start=1):
        lines.append(
            f"{idx}. [{item['sentiment_label']}] {item['title']} "
            f"(score={item['sentiment_score']}, source={item['source']})"
        )
    return "\n".join(lines)


def main() -> None:
    args = build_parser().parse_args()
    analyzer = NewsStockAnalyzer()
    result = analyzer.analyze(
        ticker=args.ticker,
        lookback_days=max(args.lookback_days, 1),
        headline_limit=max(args.headline_limit, 1),
    )
    payload = asdict(result)

    if args.json:
        print(json.dumps(payload, indent=2))
        return

    print(_render_text(payload))


if __name__ == "__main__":
    main()
