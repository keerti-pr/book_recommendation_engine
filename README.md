# Goodreads Book Recommendation Engine with Explicit Features & Sentiment Analysis

An end-to-end Python recommendation system that leverages Goodreads dataset structures, explicit metadata features (genres, authors, average ratings, page count, publication era, synopsis TF-IDF vectors), and VADER/NLP user review sentiment intensity analysis to generate sentiment-weighted book recommendations.

![ReadMind Banner](https://img.shields.gradient.is/goodreads-ai-recommender)

---

## 🌟 Key Features

- **Dataset Synthesizer & Loader (`data_loader.py`, `dataset_generator.py`)**:
  - Automatically parses standard Goodreads CSV datasets (`books.csv`, `user_reviews.csv`).
  - Bundles a rich 22-book / 250+ review sample dataset for instant zero-dependency out-of-the-box execution.

- **Explicit Feature Vectorizer (`feature_extractor.py`)**:
  - Multi-hot Genre Encodings.
  - Normalized Numerical Features (Page Length, Publication Year/Era, Average Goodreads Rating).
  - Synopses & Tags TF-IDF Vectorizer with stop-word removal and n-gram matching.
  - Author Similarity Matrix.

- **Review Sentiment Intensity Analyzer (`sentiment_analyzer.py`)**:
  - VADER Lexicon engine with negation window handling, intensity booster rules, and valence scoring.
  - Calculates book-level **Sentiment-Weighted Rating** ($0.6 \times \text{AvgRating} + 0.4 \times \text{ScaledSentiment}$).
  - Computes reader **User Passion Index** and **Controversy Score** (sentiment standard deviation).

- **Hybrid Recommendation Engine (`recommender.py`)**:
  - Multi-feature Cosine Similarity combined with user-adjustable sentiment weighting sliders.
  - Query & Vibe preference matcher ("High Enthusiasm", "Critically Acclaimed", "Balanced").

- **Modern Glassmorphic Web Dashboard (`app.py`, `static/`)**:
  - Interactive book recommendation explorer.
  - Live review sentiment analyzer workbench.
  - Similarity breakdown modal & dataset analytics charts.

- **Interactive CLI (`cli.py`)**:
  - Terminal tool to search books, run recommendations, and test sentiment analysis.

---

## 🚀 Quick Start Guide

### 1. Launch Web Dashboard & REST API
```bash
python app.py
```
Open your browser to: **`http://localhost:8000`**

### 2. Run Terminal Recommendations
```bash
# Recommend books similar to Dune (B001)
python cli.py --book-id B001

# Test custom review sentiment analysis
python cli.py --review-text "An absolute masterpiece! Deeply moving and brilliant."

# List all catalog books
python cli.py --list-books
```

---

## 📊 Recommendation Mathematics

### Composite Feature Similarity Formula
$$\text{Similarity}(B_1, B_2) = w_g \cdot S_{\text{genre}} + w_t \cdot S_{\text{TF-IDF}} + w_a \cdot S_{\text{author}} + w_n \cdot S_{\text{numerical}} + w_s \cdot S_{\text{sentiment}}$$

### Sentiment-Weighted Rating Formula
$$\text{SentimentWeightedRating} = 0.60 \cdot \text{Rating}_{\text{Goodreads}} + 0.40 \cdot \left( 3.0 + 2.0 \cdot \text{Compound}_{\text{Avg}} \right)$$

---

## 📁 Directory Structure

```
book_recommendation_engine/
│
├── app.py                   # HTTP REST API server & web application host
├── recommender.py           # Core hybrid recommendation engine
├── sentiment_analyzer.py    # VADER review sentiment analysis pipeline
├── feature_extractor.py     # Explicit feature vectorizer & similarity math
├── data_loader.py           # Dataset reader & sentiment enrichment loader
├── dataset_generator.py     # Goodreads synthetic dataset generator
├── cli.py                   # Terminal command-line interface
├── implementation_plan.md   # Architectural technical plan
├── data/                    # Generated/Loaded Goodreads CSV datasets
│   ├── books.csv
│   └── user_reviews.csv
└── static/                  # Modern Glassmorphic Web UI
    ├── index.html           # Dashboard Single-Page Web App
    ├── style.css            # Dark Mode CSS Design System
    └── app.js               # Dynamic Frontend JavaScript
```
