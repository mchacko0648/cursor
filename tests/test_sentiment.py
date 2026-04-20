from news_stock_analyzer.sentiment import HeadlineSentimentAnalyzer


def test_positive_headline_scores_positive() -> None:
    analyzer = HeadlineSentimentAnalyzer()
    result = analyzer.score("Apple beats earnings expectations and shares rally")
    assert result.label == "positive"
    assert result.score > 0


def test_negative_headline_scores_negative() -> None:
    analyzer = HeadlineSentimentAnalyzer()
    result = analyzer.score("Tesla faces lawsuit as profits drop and shares slump")
    assert result.label == "negative"
    assert result.score < 0


def test_neutral_headline_scores_neutral() -> None:
    analyzer = HeadlineSentimentAnalyzer()
    result = analyzer.score("Company announces annual shareholder meeting date")
    assert result.label == "neutral"
    assert result.score == 0
