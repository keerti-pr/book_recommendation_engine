"""
Data Loader Module for Goodreads Book Recommendation Engine.
Reads, cleans, and pre-processes Goodreads books and user review datasets.
Integrates review sentiment scores with explicit metadata.
"""

import os
import csv
from dataset_generator import generate_goodreads_dataset
from sentiment_analyzer import ReviewSentimentAnalyzer

class GoodreadsDataLoader:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.books_file = os.path.join(data_dir, "books.csv")
        self.reviews_file = os.path.join(data_dir, "user_reviews.csv")
        self.sentiment_analyzer = ReviewSentimentAnalyzer()
        
        self.books = []
        self.reviews = []
        self.book_dict = {}
        self.reviews_by_book = {}

    def load_data(self):
        """Loads books and reviews data, creating dataset if missing."""
        if not os.path.exists(self.books_file) or not os.path.exists(self.reviews_file):
            print(f"[DataLoader] Dataset files not found in '{self.data_dir}'. Generating dataset...")
            generate_goodreads_dataset(self.data_dir)

        self._load_books_csv()
        self._load_reviews_csv()
        self._enrich_books_with_sentiment()
        return self.books, self.reviews

    def _load_books_csv(self):
        self.books = []
        self.book_dict = {}
        with open(self.books_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Type conversions & normalization
                book = {
                    "book_id": str(row.get("book_id", "")).strip(),
                    "title": str(row.get("title", "")).strip(),
                    "author": str(row.get("author", "")).strip(),
                    "genres": [g.strip() for g in str(row.get("genres", "")).split(",") if g.strip()],
                    "average_rating": float(row.get("average_rating", 3.5)),
                    "ratings_count": int(row.get("ratings_count", 0)),
                    "text_reviews_count": int(row.get("text_reviews_count", 0)),
                    "num_pages": int(row.get("num_pages", 300)),
                    "publication_year": int(row.get("publication_year", 2000)),
                    "publisher": str(row.get("publisher", "")).strip(),
                    "synopsis": str(row.get("synopsis", "")).strip()
                }
                self.books.append(book)
                self.book_dict[book["book_id"]] = book

    def _load_reviews_csv(self):
        self.reviews = []
        self.reviews_by_book = {}
        if not os.path.exists(self.reviews_file):
            return

        with open(self.reviews_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                review = {
                    "review_id": str(row.get("review_id", "")).strip(),
                    "user_id": str(row.get("user_id", "")).strip(),
                    "book_id": str(row.get("book_id", "")).strip(),
                    "rating": float(row.get("rating", 3.0)),
                    "review_text": str(row.get("review_text", "")).strip(),
                    "date_added": str(row.get("date_added", "")).strip()
                }
                self.reviews.append(review)
                b_id = review["book_id"]
                if b_id not in self.reviews_by_book:
                    self.reviews_by_book[b_id] = []
                self.reviews_by_book[b_id].append(review)

    def _enrich_books_with_sentiment(self):
        """Enriches each book with sentiment metrics calculated from reader reviews."""
        for book in self.books:
            b_id = book["book_id"]
            b_reviews = self.reviews_by_book.get(b_id, [])
            
            # Analyze review sentiment
            sent_metrics = self.sentiment_analyzer.aggregate_book_sentiment(b_reviews)
            
            book["sentiment_avg_compound"] = sent_metrics["avg_compound"]
            book["sentiment_pos_rate"] = sent_metrics["pos_rate"]
            book["passion_index"] = sent_metrics["passion_index"]
            book["controversy_index"] = sent_metrics["controversy_index"]
            book["review_count_loaded"] = sent_metrics["review_count"]
            
            # Sentiment-Weighted Rating formula:
            # 60% Goodreads star rating + 40% reader sentiment score scaled to 5-star scale
            sentiment_scaled_rating = 3.0 + (2.0 * sent_metrics["avg_compound"])
            sentiment_weighted = (0.60 * book["average_rating"]) + (0.40 * sentiment_scaled_rating)
            book["sentiment_weighted_rating"] = round(sentiment_weighted, 2)

if __name__ == "__main__":
    loader = GoodreadsDataLoader()
    books, reviews = loader.load_data()
    print(f"[DataLoader] Loaded {len(books)} books and {len(reviews)} user reviews.")
    if books:
        print("Sample enriched book:", books[0])
