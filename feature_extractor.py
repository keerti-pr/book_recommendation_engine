"""
Feature Extractor Engine for Goodreads Book Recommendation System.
Extracts explicit features (genres, author, pages, year, ratings) and text TF-IDF features.
Computes similarity matrices across explicit and text representations.
"""

import math
import re
from collections import Counter

class ExplicitFeatureExtractor:
    def __init__(self):
        self.vocabulary = {}
        self.idf = {}
        self.genre_vocab = []
        self.books = []

    def fit_transform(self, books: list):
        """Fits feature representations on book dataset and extracts feature vectors."""
        self.books = books
        
        # 1. Build Genre Vocabulary
        all_genres = set()
        for b in books:
            for g in b.get("genres", []):
                all_genres.add(g.lower())
        self.genre_vocab = sorted(list(all_genres))

        # 2. Build TF-IDF Vocabulary for Book Synopses and Titles
        docs = [self._clean_text(f"{b['title']} {b['author']} {' '.join(b['genres'])} {b['synopsis']}") for b in books]
        self._build_tfidf(docs)

        # 3. Vectorize all books
        feature_vectors = []
        for i, b in enumerate(books):
            vec = self.extract_book_features(b, docs[i])
            feature_vectors.append(vec)

        return feature_vectors

    def extract_book_features(self, book: dict, cleaned_doc: str = None) -> dict:
        """Extracts complete feature dictionary for a single book."""
        if cleaned_doc is None:
            cleaned_doc = self._clean_text(f"{book['title']} {book['author']} {' '.join(book.get('genres', []))} {book['synopsis']}")

        # Multi-hot genre vector
        b_genres = set(g.lower() for g in book.get("genres", []))
        genre_vec = [1.0 if g in b_genres else 0.0 for g in self.genre_vocab]

        # Normalized Numerical Features
        pages_norm = min(1.0, book.get("num_pages", 300) / 1000.0)
        year_norm = (book.get("publication_year", 2000) - 1900) / 130.0 # scale 1900-2030
        rating_norm = book.get("average_rating", 3.5) / 5.0
        sentiment_norm = (book.get("sentiment_avg_compound", 0.0) + 1.0) / 2.0
        weighted_rating_norm = book.get("sentiment_weighted_rating", 3.5) / 5.0

        # TF-IDF vector for doc
        tfidf_vec = self._compute_tfidf_vector(cleaned_doc)

        return {
            "book_id": book["book_id"],
            "genre_vec": genre_vec,
            "numerical_vec": [pages_norm, year_norm, rating_norm, sentiment_norm, weighted_rating_norm],
            "tfidf_vec": tfidf_vec,
            "author": book.get("author", "").lower()
        }

    def compute_similarity(self, vec_a: dict, vec_b: dict, weights: dict = None) -> dict:
        """
        Computes composite similarity breakdown between two book feature vectors.
        Weights default to balanced explicit feature importance.
        """
        if weights is None:
            weights = {
                "genre": 0.35,
                "text_tfidf": 0.30,
                "author": 0.15,
                "numerical": 0.10,
                "sentiment": 0.10
            }

        # Genre Jaccard/Cosine Similarity
        g_sim = self._cosine_sim(vec_a["genre_vec"], vec_b["genre_vec"])

        # Text TF-IDF Cosine Similarity
        t_sim = self._dict_cosine_sim(vec_a["tfidf_vec"], vec_b["tfidf_vec"])

        # Author exact match similarity
        a_sim = 1.0 if vec_a["author"] == vec_b["author"] and vec_a["author"] else 0.0

        # Numerical similarity (1 - euclidean distance)
        n_dist = math.sqrt(sum((x - y) ** 2 for x, y in zip(vec_a["numerical_vec"], vec_b["numerical_vec"])))
        n_sim = max(0.0, 1.0 - (n_dist / math.sqrt(len(vec_a["numerical_vec"]))))

        # Sentiment alignment similarity
        s_diff = abs(vec_a["numerical_vec"][3] - vec_b["numerical_vec"][3]) # index 3 is sentiment_norm
        s_sim = max(0.0, 1.0 - s_diff)

        # Total Composite Similarity
        total_sim = (
            weights["genre"] * g_sim +
            weights["text_tfidf"] * t_sim +
            weights["author"] * a_sim +
            weights["numerical"] * n_sim +
            weights["sentiment"] * s_sim
        )

        return {
            "total_similarity": round(total_sim, 4),
            "genre_similarity": round(g_sim, 4),
            "text_similarity": round(t_sim, 4),
            "author_similarity": round(a_sim, 4),
            "numerical_similarity": round(n_sim, 4),
            "sentiment_similarity": round(s_sim, 4)
        }

    def _clean_text(self, text: str) -> str:
        text = text.lower()
        text = re.sub(r"[^\w\s]", " ", text)
        words = [w for w in text.split() if len(w) > 2 and w not in STOP_WORDS]
        return " ".join(words)

    def _build_tfidf(self, docs: list):
        doc_counts = Counter()
        N = len(docs)
        for doc in docs:
            words = set(doc.split())
            for w in words:
                doc_counts[w] += 1

        self.idf = {w: math.log((N + 1) / (count + 1)) + 1.0 for w, count in doc_counts.items()}

    def _compute_tfidf_vector(self, cleaned_doc: str) -> dict:
        words = cleaned_doc.split()
        if not words:
            return {}
        counts = Counter(words)
        total = len(words)
        tfidf = {}
        for w, c in counts.items():
            tf = c / total
            idf = self.idf.get(w, 1.0)
            tfidf[w] = tf * idf
        return tfidf

    def _cosine_sim(self, vec1: list, vec2: list) -> float:
        dot = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(b * b for b in vec2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)

    def _dict_cosine_sim(self, d1: dict, d2: dict) -> float:
        common_keys = set(d1.keys()) & set(d2.keys())
        if not common_keys:
            return 0.0
        dot = sum(d1[k] * d2[k] for k in common_keys)
        norm1 = math.sqrt(sum(v * v for v in d1.values()))
        norm2 = math.sqrt(sum(v * v for v in d2.values()))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)

STOP_WORDS = {
    "the", "a", "an", "and", "or", "but", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would", "shall",
    "should", "may", "might", "must", "can", "could", "of", "in", "to", "for",
    "with", "on", "at", "by", "from", "up", "about", "into", "over", "after",
    "this", "that", "these", "those", "it", "its", "his", "her", "their", "them"
}

if __name__ == "__main__":
    extractor = ExplicitFeatureExtractor()
    sample_books = [
        {"book_id": "1", "title": "Dune", "author": "Frank Herbert", "genres": ["Sci-Fi", "Space"], "synopsis": "Desert planet arrakis spice", "average_rating": 4.27, "num_pages": 688, "publication_year": 1965, "sentiment_avg_compound": 0.8},
        {"book_id": "2", "title": "Foundation", "author": "Isaac Asimov", "genres": ["Sci-Fi", "Space"], "synopsis": "Galactic empire foundation darkness", "average_rating": 4.16, "num_pages": 255, "publication_year": 1951, "sentiment_avg_compound": 0.7}
    ]
    vecs = extractor.fit_transform(sample_books)
    sim = extractor.compute_similarity(vecs[0], vecs[1])
    print("Similarity between Dune and Foundation:", sim)
