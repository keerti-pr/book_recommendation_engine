"""
Hybrid Book Recommendation Engine for Goodreads Dataset.
Combines explicit feature similarities with review sentiment analysis and user preference filters.
"""

from data_loader import GoodreadsDataLoader
from feature_extractor import ExplicitFeatureExtractor
from sentiment_analyzer import ReviewSentimentAnalyzer

class GoodreadsBookRecommender:
    def __init__(self, data_dir="data"):
        self.loader = GoodreadsDataLoader(data_dir=data_dir)
        self.feature_extractor = ExplicitFeatureExtractor()
        self.sentiment_analyzer = ReviewSentimentAnalyzer()
        
        self.books = []
        self.reviews = []
        self.book_map = {}
        self.vectors_by_id = {}

    def initialize(self):
        """Loads data, initializes feature vectors, and sets up recommendation indexes."""
        self.books, self.reviews = self.loader.load_data()
        self.book_map = {b["book_id"]: b for b in self.books}
        
        # Fit and extract feature vectors
        feature_vecs = self.feature_extractor.fit_transform(self.books)
        self.vectors_by_id = {v["book_id"]: v for v in feature_vecs}
        print(f"[Recommender] Engine initialized with {len(self.books)} books and {len(self.vectors_by_id)} vectors.")

    def recommend_by_book(self, seed_book_id: str, top_n: int = 6, 
                          sentiment_weight: float = 0.35, 
                          genre_filter: str = None, 
                          max_pages: int = None, 
                          min_year: int = None) -> list:
        """
        Recommends books similar to a seed book ID using explicit features + review sentiment weighting.
        """
        if seed_book_id not in self.book_map:
            raise ValueError(f"Book ID '{seed_book_id}' not found in catalog.")

        seed_book = self.book_map[seed_book_id]
        seed_vec = self.vectors_by_id[seed_book_id]

        recommendations = []

        # Weights configuration considering user-defined sentiment_weight
        remaining_weight = 1.0 - sentiment_weight
        weights = {
            "genre": remaining_weight * 0.45,
            "text_tfidf": remaining_weight * 0.35,
            "author": remaining_weight * 0.20,
            "numerical": 0.0,
            "sentiment": sentiment_weight
        }

        for book in self.books:
            b_id = book["book_id"]
            if b_id == seed_book_id:
                continue

            # Filtering constraints
            if genre_filter and genre_filter.lower() != "all":
                b_genres = [g.lower() for g in book.get("genres", [])]
                if genre_filter.lower() not in b_genres:
                    continue

            if max_pages and book.get("num_pages", 0) > max_pages:
                continue

            if min_year and book.get("publication_year", 0) < min_year:
                continue

            target_vec = self.vectors_by_id[b_id]
            sim_breakdown = self.feature_extractor.compute_similarity(seed_vec, target_vec, weights=weights)
            
            # Sentiment score boost
            pos_rate = book.get("sentiment_pos_rate", 0.5)
            sentiment_compound = book.get("sentiment_avg_compound", 0.0)
            
            # Score formula: base similarity + sentiment boost
            sentiment_boost = (pos_rate * 0.15) + (sentiment_compound * 0.10)
            final_match_score = min(1.0, max(0.0, sim_breakdown["total_similarity"] + sentiment_boost))

            recommendations.append({
                "book": book,
                "match_score": round(final_match_score * 100, 1),
                "similarity_breakdown": sim_breakdown,
                "sentiment_metrics": {
                    "avg_compound": book.get("sentiment_avg_compound", 0.0),
                    "positivity_rate": round(book.get("sentiment_pos_rate", 0.5) * 100, 1),
                    "sentiment_weighted_rating": book.get("sentiment_weighted_rating", 3.5),
                    "passion_index": book.get("passion_index", 0.5),
                    "controversy_index": book.get("controversy_index", 0.0)
                }
            })

        # Sort descending by match_score
        recommendations.sort(key=lambda x: x["match_score"], reverse=True)
        return recommendations[:top_n]

    def recommend_by_query(self, query: str = "", genres: list = None, 
                           sentiment_preference: str = "balanced", 
                           top_n: int = 6) -> list:
        """
        Recommends books based on user query keywords, selected genres, and sentiment preference.
        Sentiment preferences:
        - 'high_enthusiasm': prioritize books with high passion index and positive sentiment
        - 'critically_acclaimed': prioritize books with high sentiment weighted ratings
        - 'balanced': standard composite rating & sentiment score
        """
        results = []
        cleaned_query = self.feature_extractor._clean_text(query) if query else ""
        query_tfidf = self.feature_extractor._compute_tfidf_vector(cleaned_query) if cleaned_query else {}

        for book in self.books:
            b_id = book["book_id"]
            b_genres = [g.lower() for g in book.get("genres", [])]

            # Genre filter match
            genre_match = 1.0
            if genres and len(genres) > 0:
                matching_genres = set([g.lower() for g in genres]) & set(b_genres)
                if not matching_genres:
                    continue
                genre_match = len(matching_genres) / len(genres)

            # Query TF-IDF similarity
            target_vec = self.vectors_by_id[b_id]
            t_sim = self.feature_extractor._dict_cosine_sim(query_tfidf, target_vec["tfidf_vec"]) if query_tfidf else 0.5

            # Sentiment preference factor
            pos_rate = book.get("sentiment_pos_rate", 0.5)
            avg_compound = book.get("sentiment_avg_compound", 0.0)
            passion = book.get("passion_index", 0.5)
            weighted_rating = book.get("sentiment_weighted_rating", 3.5) / 5.0

            if sentiment_preference == "high_enthusiasm":
                s_factor = (pos_rate * 0.4) + (passion * 0.4) + ((avg_compound + 1) / 2 * 0.2)
            elif sentiment_preference == "critically_acclaimed":
                s_factor = (weighted_rating * 0.7) + (pos_rate * 0.3)
            else: # balanced
                s_factor = ((avg_compound + 1) / 2 * 0.5) + (pos_rate * 0.5)

            composite_score = (genre_match * 0.35) + (t_sim * 0.35) + (s_factor * 0.30)
            match_percentage = round(min(1.0, max(0.0, composite_score)) * 100, 1)

            results.append({
                "book": book,
                "match_score": match_percentage,
                "sentiment_factor": round(s_factor, 2)
            })

        results.sort(key=lambda x: x["match_score"], reverse=True)
        return results[:top_n]

    def get_catalog(self) -> list:
        return self.books

    def get_book_details(self, book_id: str) -> dict:
        book = self.book_map.get(book_id)
        if not book:
            return None
        b_reviews = self.loader.reviews_by_book.get(book_id, [])
        return {
            "book": book,
            "reviews": b_reviews,
            "reviews_analyzed_count": len(b_reviews)
        }

if __name__ == "__main__":
    recommender = GoodreadsBookRecommender()
    recommender.initialize()
    seed = recommender.books[0]["book_id"]
    recs = recommender.recommend_by_book(seed_book_id=seed, top_n=3)
    print(f"Top 3 recommendations for '{recommender.books[0]['title']}':")
    for r in recs:
        print(f" - {r['book']['title']} by {r['book']['author']} (Match Score: {r['match_score']}%)")
