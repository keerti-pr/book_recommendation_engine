"""
Sentiment Analyzer Module for Goodreads Book Review Analysis.
Uses VADER lexicon algorithms with negation handling, intensity boosters, and valence scoring.
Includes fallbacks to external libraries (vaderSentiment / NLTK) if installed.
"""

import math
import re

# Built-in Sentiment Lexicon with intensity valence scores
DEFAULT_LEXICON = {
    # Strong positive words (+2.0 to +4.0)
    "masterpiece": 3.6, "brilliant": 3.4, "phenomenal": 3.5, "breathtaking": 3.4,
    "captivated": 3.1, "exquisite": 3.2, "triumphant": 3.3, "unforgettable": 3.0,
    "genius": 3.5, "outstanding": 3.2, "exceptional": 3.3, "sublime": 3.2,
    "captivating": 3.0, "fascinating": 2.8, "heartwarming": 2.7, "thrilling": 2.6,
    "amazing": 2.8, "awesome": 2.9, "excellent": 2.8, "love": 2.6,
    "loved": 2.7, "favorite": 2.8, "enjoyed": 2.2, "great": 2.1,
    "good": 1.7, "solid": 1.5, "top-notch": 2.9, "recommend": 2.0,
    
    # Strong negative words (-2.0 to -4.0)
    "disappointing": -2.8, "disappointment": -2.7, "disappointed": -2.6,
    "terrible": -3.0, "horrible": -3.2, "awful": -3.0, "boring": -2.5,
    "tedious": -2.4, "frustrating": -2.5, "predictable": -1.8, "flat": -1.9,
    "unlikable": -2.2, "letdown": -2.5, "repetitive": -2.0, "tiresome": -2.2,
    "poorly": -2.3, "unbearable": -3.1, "hate": -2.7, "hated": -2.8,
    "waste": -2.6, "confusing": -1.8, "slow": -1.2, "fail": -2.2,
    "failed": -2.3, "rubbish": -2.9, "garbage": -3.2,
    
    # Modifiers / Boosters
    "very": 0.3, "extremely": 0.5, "deeply": 0.4, "completely": 0.4,
    "totally": 0.4, "highly": 0.4, "incredibly": 0.5, "so": 0.2,
    "somewhat": -0.2, "slightly": -0.2, "barely": -0.3, "hardly": -0.4
}

NEGATIONS = {
    "not", "no", "never", "n't", "neither", "nor", "hardly", "scarcely",
    "barely", "lack", "lacking", "without", "failed"
}

class ReviewSentimentAnalyzer:
    def __init__(self):
        """Initializes the sentiment analyzer, checking for external libraries if available."""
        self.use_external = False
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            self.vader = SentimentIntensityAnalyzer()
            self.use_external = True
        except ImportError:
            try:
                import nltk
                from nltk.sentiment.vader import SentimentIntensityAnalyzer
                nltk.download('vader_lexicon', quiet=True)
                self.vader = SentimentIntensityAnalyzer()
                self.use_external = True
            except Exception:
                self.use_external = False
        
        self.lexicon = DEFAULT_LEXICON

    def analyze_text(self, text: str) -> dict:
        """
        Analyzes review text and returns sentiment dictionary:
        { 'neg': float, 'neu': float, 'pos': float, 'compound': float, 'sentiment_label': str }
        """
        if not text or not text.strip():
            return {'neg': 0.0, 'neu': 1.0, 'pos': 0.0, 'compound': 0.0, 'sentiment_label': 'Neutral'}

        if self.use_external:
            scores = self.vader.polarity_scores(text)
            compound = scores['compound']
        else:
            scores = self._custom_vader_score(text)
            compound = scores['compound']

        if compound >= 0.25:
            label = "Very Positive" if compound >= 0.65 else "Positive"
        elif compound <= -0.25:
            label = "Very Negative" if compound <= -0.65 else "Negative"
        else:
            label = "Neutral"

        scores['sentiment_label'] = label
        return scores

    def _custom_vader_score(self, text: str) -> dict:
        """Custom VADER-style sentiment scoring implementation with negation and intensity rules."""
        words = re.findall(r"\b[\w']+\b|[!]", text)
        if not words:
            return {'neg': 0.0, 'neu': 1.0, 'pos': 0.0, 'compound': 0.0}

        valences = []
        i = 0
        while i < len(words):
            word = words[i].lower()
            if word in self.lexicon:
                valence = self.lexicon[word]
                
                # Check for ALL CAPS emphasis booster
                if words[i].isupper() and len(words[i]) > 1:
                    valence += 0.5 if valence > 0 else -0.5

                # Check preceding window for boosters or negations
                booster = 0.0
                is_negated = False
                window_start = max(0, i - 3)
                for j in range(window_start, i):
                    prev_word = words[j].lower()
                    if prev_word in NEGATIONS:
                        is_negated = True
                    if prev_word in self.lexicon and self.lexicon[prev_word] in [-0.4, -0.3, -0.2, 0.2, 0.3, 0.4, 0.5]:
                        booster += self.lexicon[prev_word]

                valence += (booster if valence > 0 else -booster)
                if is_negated:
                    valence *= -0.74

                valences.append(valence)
            elif word == "!":
                if valences:
                    valences[-1] += 0.3 if valences[-1] > 0 else -0.3
            i += 1

        if not valences:
            return {'neg': 0.0, 'neu': 1.0, 'pos': 0.0, 'compound': 0.0}

        total_score = sum(valences)
        # Normalize compound score to range [-1.0, +1.0] using standard VADER normalization equation
        compound = total_score / math.sqrt((total_score ** 2) + 15)

        pos_sum = sum(v for v in valences if v > 0)
        neg_sum = sum(abs(v) for v in valences if v < 0)
        total_valence = pos_sum + neg_sum + len(words)

        pos = round(pos_sum / total_valence, 3)
        neg = round(neg_sum / total_valence, 3)
        neu = round(1.0 - (pos + neg), 3)

        return {
            'neg': max(0.0, neg),
            'neu': max(0.0, neu),
            'pos': max(0.0, pos),
            'compound': round(compound, 4)
        }

    def aggregate_book_sentiment(self, reviews: list) -> dict:
        """
        Aggregates list of review dicts for a specific book.
        Returns sentiment metrics:
        - avg_compound: float
        - pos_rate: float (% of positive reviews)
        - sentiment_weighted_rating: float
        - passion_index: float
        - controversy_index: float
        - top_phrases: list
        """
        if not reviews:
            return {
                'avg_compound': 0.0,
                'pos_rate': 0.5,
                'sentiment_weighted_rating': 3.5,
                'passion_index': 0.5,
                'controversy_index': 0.0,
                'review_count': 0
            }

        compound_scores = []
        pos_count = 0
        
        for r in reviews:
            res = self.analyze_text(r.get('review_text', ''))
            compound_scores.append(res['compound'])
            if res['compound'] >= 0.1:
                pos_count += 1

        n = len(compound_scores)
        avg_compound = sum(compound_scores) / n
        pos_rate = pos_count / n

        # Passion index: average absolute compound score (measures emotional engagement)
        passion_index = sum(abs(c) for c in compound_scores) / n

        # Controversy index: standard deviation of compound scores
        variance = sum((c - avg_compound) ** 2 for c in compound_scores) / n
        controversy_index = math.sqrt(variance)

        return {
            'avg_compound': round(avg_compound, 3),
            'pos_rate': round(pos_rate, 3),
            'passion_index': round(passion_index, 3),
            'controversy_index': round(controversy_index, 3),
            'review_count': n
        }

if __name__ == "__main__":
    analyzer = ReviewSentimentAnalyzer()
    sample_text = "An absolute masterpiece! The world building was brilliant and emotional."
    print("Sample Analysis:", analyzer.analyze_text(sample_text))
