# News + Stock Trend Analyzer

Small Python project that reads recent news headlines, scores headline sentiment, and compares it against short-term stock trend indicators.

## Features

- Pulls recent headlines from RSS feeds (Google News + MarketWatch)
- Computes rule-based sentiment per headline (`positive`, `neutral`, `negative`)
- Fetches recent price history using Yahoo Finance
- Calculates daily return, 5-day trend, and 5/20-day moving-average signal
- Produces an alignment score between news sentiment and price direction
- Includes a CLI and unit tests

## Quick Start

### 1) Create a virtual environment and install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e ".[dev]"
```

### 2) Run an analysis

```bash
news-stock-analyzer AAPL --lookback-days 7 --headline-limit 40
```

For JSON output:

```bash
news-stock-analyzer AAPL --json
```

## Example Output

```text
Ticker: AAPL
Average sentiment: 0.117
Sentiment distribution: {'positive': 11, 'neutral': 23, 'negative': 6}
Daily return (%): 0.92
5-day trend (%): 2.34
Moving-average signal: bullish
Alignment score: 1.0
Interpretation: Positive news tone aligns with rising price trend and bullish moving-average signal.
```

## Project Structure

```text
src/news_stock_analyzer/
  analyzer.py      # Core news + trend analysis logic
  cli.py           # Command-line interface
  data_sources.py  # RSS + price data retrieval
  sentiment.py     # Rule-based sentiment scoring
tests/
  test_analyzer.py
  test_sentiment.py
```

## Notes

- This is a research/educational project, not investment advice.
- The sentiment model is intentionally lightweight and explainable.
- You can improve accuracy by replacing the rule-based scorer with an ML/NLP model later.
