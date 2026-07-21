# Goodreads Book Recommendation Engine with Explicit Features & Sentiment Analysis

Build a comprehensive, modular Python-based Book Recommendation Engine paired with a modern, high-aesthetic web dashboard interface. The system will leverage Goodreads dataset structures (supporting both standard Kaggle Goodreads datasets and a realistic bundled dataset synthesizer), explicit metadata features (genres, authors, rating, page count, publication era, tags), and VADER/NLP-driven user review sentiment analysis to generate sentiment-aware personalized book recommendations.

## Core Features & Architecture

```
                                  ┌───────────────────────────┐
                                  │   Goodreads Dataset       │
                                  │ (Books & User Reviews CSV)│
                                  └─────────────┬─────────────┘
                                                │
                 ┌──────────────────────────────┴──────────────────────────────┐
                 ▼                                                             ▼
  ┌─────────────────────────────┐                               ┌─────────────────────────────┐
  │  Explicit Feature Pipeline  │                               │  Review Sentiment Pipeline  │
  │ - Categorical: Author, Genre│                               │ - Text Processing / NLP     │
  │ - Numerical: Rating, Pages  │                               │ - VADER Sentiment Scoring   │
  │ - TF-IDF: Synopsis & Tags   │                               │ - Aggregated Review Metrics │
  └──────────────┬──────────────┘                               └──────────────┬──────────────┘
                 │                                                             │
                 └──────────────────────────────┬──────────────────────────────┘
                                                │
                                                ▼
                                ┌──────────────────────────────┐
                                │ Hybrid Recommendation Engine │
                                │ - Cosine Feature Similarity  │
                                │ - Sentiment Weighting & Boost│
                                │ - User Preference Filter     │
                                └──────────────┬───────────────┘
                                               │
                                               ▼
                                ┌──────────────────────────────┐
                                │  Web Dashboard & REST API    │
                                │ - Interactive Book Explorer  │
                                │ - Live Review Analyzer       │
                                │ - Feature Breakdown Cards    │
                                └──────────────────────────────┘
```

### Key Technical Components

1. **Data Processing & Dataset Management (`data_loader.py` & `dataset_generator.py`)**:
   - Parses standard Goodreads dataset CSVs (`books.csv`, `reviews.csv`).
   - Includes a rich, realistic Goodreads synthetic dataset generator (covering 50+ classic/contemporary books, 200+ detailed user reviews, genres, ratings, page counts, and publication years) so the project runs immediately out-of-the-box.

2. **Explicit Feature Engineering & NLP Vectorization (`feature_extractor.py`)**:
   - Extracts explicit features: Author similarity, Genre multi-hot encoding, Page count ranges, Publication era, and Average Rating normalization.
   - Text vectorization using TF-IDF on book synopses, titles, and tag keywords.

3. **User Review Sentiment Analysis Pipeline (`sentiment_analyzer.py`)**:
   - Evaluates review text sentiment using VADER / NLP Intensity Analyzer (Positivity, Negativity, Neutrality, Compound Score).
   - Computes book-level sentiment metrics:
     - **Sentiment-Weighted Rating**: Combines Goodreads star ratings with reader review sentiment.
     - **User Passion Index**: Quantifies emotional intensity in user reviews.
     - **Controversy Index**: Highlights books with polar opposite review sentiments.
   - Extracts top positive & critical sentiment key phrases per book.

4. **Hybrid Recommendation Engine (`recommender.py`)**:
   - **Content Similarity**: Computes cosine similarity across combined metadata vectors & TF-IDF matrices.
   - **Sentiment Alignment**: Adjusts candidate scores using sentiment weights based on reader preference (e.g. "Highly Enthusiastic Reviews", "Critically Acclaimed", "Thought-Provoking").
   - **Dynamic Querying & Filtering**: Supports seed-book lookup, genre multi-selection, page length bounds, publication era filtering, and custom sentiment sliders.

5. **REST API & Web Application (`app.py` & `static/index.html`, `static/style.css`, `static/app.js`)**:
   - Python HTTP server / Flask REST API serving endpoints for:
     - `/api/books` - Catalog retrieval with search & genre filtering.
     - `/api/recommend` - Core hybrid recommendation engine.
     - `/api/analyze-review` - Live VADER sentiment analyzer for custom user review texts.
     - `/api/analytics` - Dataset insights, sentiment vs rating distribution.
   - Modern, glassmorphic UI styled with dark-mode aesthetic, vibrant gradients, animated recommendation score badges, interactive radar/breakdown charts, and live review analyzer workbench.
