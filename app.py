"""
Web Application & REST API Server for Goodreads Book Recommendation Engine.
Serves interactive dashboard and REST API using standard Python HTTP server (zero external dependencies required).
"""

import os
import json
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
from recommender import GoodreadsBookRecommender
from sentiment_analyzer import ReviewSentimentAnalyzer

# Global Engine Instances
RECOMMENDER = None
SENTIMENT_ANALYZER = None
PORT = 8000
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

class RecommendationAPIHandler(BaseHTTPRequestHandler):
    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def _send_file(self, filepath, content_type):
        if not os.path.exists(filepath):
            self.send_error(404, "File Not Found")
            return
        with open(filepath, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(content)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        if path == "/" or path == "/index.html":
            self._send_file(os.path.join(STATIC_DIR, "index.html"), "text/html; charset=utf-8")
        elif path.startswith("/static/"):
            rel_path = path[8:]
            filepath = os.path.join(STATIC_DIR, rel_path)
            mime = "text/css" if path.endswith(".css") else ("application/javascript" if path.endswith(".js") else "text/plain")
            self._send_file(filepath, mime)
        elif path == "/api/books":
            books = RECOMMENDER.get_catalog()
            self._send_json({"status": "success", "total": len(books), "books": books})
        elif path == "/api/analytics":
            books = RECOMMENDER.get_catalog()
            genres_count = {}
            for b in books:
                for g in b.get("genres", []):
                    genres_count[g] = genres_count.get(g, 0) + 1
            
            top_sentiment = sorted(books, key=lambda x: x.get("sentiment_weighted_rating", 0), reverse=True)[:5]
            
            self._send_json({
                "status": "success",
                "total_books": len(books),
                "total_reviews": len(RECOMMENDER.reviews),
                "genre_distribution": genres_count,
                "top_sentiment_books": top_sentiment
            })
        else:
            self.send_error(404, "Endpoint Not Found")

    def do_POST(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        content_length = int(self.headers.get("Content-Length", 0))
        body_str = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
        try:
            payload = json.loads(body_str)
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON body"}, status=400)
            return

        if path == "/api/recommend":
            seed_id = payload.get("seed_book_id")
            if not seed_id:
                self._send_json({"error": "seed_book_id is required"}, status=400)
                return
            
            sentiment_weight = float(payload.get("sentiment_weight", 0.35))
            genre_filter = payload.get("genre_filter", "all")
            max_pages = int(payload.get("max_pages")) if payload.get("max_pages") else None
            min_year = int(payload.get("min_year")) if payload.get("min_year") else None
            top_n = int(payload.get("top_n", 6))

            try:
                recs = RECOMMENDER.recommend_by_book(
                    seed_book_id=seed_id,
                    top_n=top_n,
                    sentiment_weight=sentiment_weight,
                    genre_filter=genre_filter,
                    max_pages=max_pages,
                    min_year=min_year
                )
                seed_book = RECOMMENDER.book_map.get(seed_id)
                self._send_json({
                    "status": "success",
                    "seed_book": seed_book,
                    "count": len(recs),
                    "recommendations": recs
                })
            except ValueError as e:
                self._send_json({"error": str(e)}, status=404)

        elif path == "/api/query-recommend":
            query = payload.get("query", "")
            genres = payload.get("genres", [])
            sentiment_pref = payload.get("sentiment_preference", "balanced")
            top_n = int(payload.get("top_n", 6))

            recs = RECOMMENDER.recommend_by_query(
                query=query,
                genres=genres,
                sentiment_preference=sentiment_pref,
                top_n=top_n
            )
            self._send_json({
                "status": "success",
                "count": len(recs),
                "recommendations": recs
            })

        elif path == "/api/analyze-review":
            review_text = payload.get("review_text", "")
            if not review_text:
                self._send_json({"error": "review_text is required"}, status=400)
                return
            res = SENTIMENT_ANALYZER.analyze_text(review_text)
            self._send_json({"status": "success", "result": res})
        else:
            self.send_error(404, "Endpoint Not Found")

def run_server(port=PORT):
    global RECOMMENDER, SENTIMENT_ANALYZER
    print("[Server] Initializing Goodreads Recommendation Engine...")
    RECOMMENDER = GoodreadsBookRecommender()
    RECOMMENDER.initialize()
    SENTIMENT_ANALYZER = ReviewSentimentAnalyzer()

    server_address = ("", port)
    httpd = HTTPServer(server_address, RecommendationAPIHandler)
    print(f"\n" + "=" * 65)
    print(f"🚀 Goodreads Book Recommendation Engine Web Dashboard Live!")
    print(f"   Local Server URL: http://localhost:{port}")
    print("=" * 65 + "\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[Server] Shutting down gracefully.")

if __name__ == "__main__":
    run_server()
