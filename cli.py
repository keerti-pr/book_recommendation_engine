"""
Command Line Interface (CLI) for Goodreads Book Recommendation Engine.
Allows interactive recommendations, review sentiment analysis, and dataset exploration in terminal.
"""

import sys
import argparse
from recommender import GoodreadsBookRecommender
from sentiment_analyzer import ReviewSentimentAnalyzer

def print_header(title):
    print("\n" + "=" * 65)
    print(f"   {title}")
    print("=" * 65)

def main():
    parser = argparse.ArgumentParser(description="Goodreads Book Recommendation & Review Sentiment Analysis Engine")
    parser.add_argument("--book-id", type=str, help="Seed Book ID for recommendations (e.g. B001)")
    parser.add_argument("--query", type=str, help="Search query string or keywords")
    parser.add_argument("--review-text", type=str, help="Custom review text to analyze sentiment for")
    parser.add_argument("--top-n", type=int, default=5, help="Number of recommendations to return (default: 5)")
    parser.add_argument("--sentiment-weight", type=float, default=0.35, help="Sentiment weight factor 0.0 to 1.0 (default: 0.35)")
    parser.add_argument("--list-books", action="store_true", help="List all books in catalog")

    args = parser.parse_args()

    recommender = GoodreadsBookRecommender()
    recommender.initialize()
    sentiment_analyzer = ReviewSentimentAnalyzer()

    # 1. Custom Review Sentiment Analysis
    if args.review_text:
        print_header("LIVE USER REVIEW SENTIMENT ANALYSIS")
        print(f"Review Text: \"{args.review_text}\"\n")
        res = sentiment_analyzer.analyze_text(args.review_text)
        print(f"Sentiment Label:  {res['sentiment_label'].upper()}")
        print(f"Compound Score:   {res['compound']:+.4f}  (range: -1.0 to +1.0)")
        print(f"Positivity Ratio: {res['pos'] * 100:.1f}%")
        print(f"Neutrality Ratio: {res['neu'] * 100:.1f}%")
        print(f"Negativity Ratio: {res['neg'] * 100:.1f}%")
        return

    # 2. List Catalog
    if args.list_books:
        print_header("GOODREADS CATALOG BOOKS")
        for b in recommender.get_catalog():
            print(f"[{b['book_id']}] {b['title']:<28} | {b['author']:<20} | Rating: {b['average_rating']} | SentWeighted: {b['sentiment_weighted_rating']}")
        return

    # 3. Recommend by Seed Book
    if args.book_id:
        seed = args.book_id
        if seed not in recommender.book_map:
            print(f"Error: Book ID '{seed}' not found in catalog.")
            return
        
        seed_book = recommender.book_map[seed]
        print_header(f"RECOMMENDATIONS FOR: '{seed_book['title']}' by {seed_book['author']}")
        print(f"Seed Genres: {', '.join(seed_book['genres'])}")
        print(f"Goodreads Avg Rating: {seed_book['average_rating']} / 5.0 | Reader Review Positivity: {seed_book['sentiment_pos_rate']*100:.1f}%\n")

        recs = recommender.recommend_by_book(seed_book_id=seed, top_n=args.top_n, sentiment_weight=args.sentiment_weight)

        for i, rec in enumerate(recs, 1):
            b = rec["book"]
            sim = rec["similarity_breakdown"]
            s_met = rec["sentiment_metrics"]
            print(f"{i}. {b['title']} by {b['author']}  [Match: {rec['match_score']}%]")
            print(f"   Genres: {', '.join(b['genres'])} | Pages: {b['num_pages']} | Year: {b['publication_year']}")
            print(f"   Explicit Feature Similarity Breakdown: Genre={sim['genre_similarity']*100:.0f}% | Text={sim['text_similarity']*100:.0f}% | Author={sim['author_similarity']*100:.0f}%")
            print(f"   Sentiment Metrics: AvgCompound={s_met['avg_compound']:+.2f} | Positivity={s_met['positivity_rate']}% | SentWeightedRating={s_met['sentiment_weighted_rating']}/5.0")
            print("-" * 65)
        return

    # 4. Interactive Mode if no flags passed
    print_header("GOODREADS BOOK RECOMMENDATION ENGINE")
    print(f"Catalog loaded: {len(recommender.books)} books.")
    print("Available Commands:")
    print(" 1. Recommend by Seed Book")
    print(" 2. Search & Recommend by Query")
    print(" 3. Analyze Custom Review Sentiment")
    print(" 4. List All Catalog Books")
    print(" 5. Exit\n")

    try:
        choice = input("Select an option (1-5): ").strip()
        if choice == "1":
            print("\nAvailable Books:")
            for b in recommender.books[:10]:
                print(f" - [{b['book_id']}] {b['title']} by {b['author']}")
            b_id = input("\nEnter Book ID (e.g. B001): ").strip()
            if b_id in recommender.book_map:
                recs = recommender.recommend_by_book(seed_book_id=b_id, top_n=5)
                print(f"\nTop Recommendations for {recommender.book_map[b_id]['title']}:")
                for r in recs:
                    print(f" -> {r['book']['title']} by {r['book']['author']} (Match Score: {r['match_score']}%)")
            else:
                print("Invalid Book ID.")
        elif choice == "2":
            q = input("Enter genre or keywords (e.g. space opera cyberpunk): ").strip()
            recs = recommender.recommend_by_query(query=q, top_n=5)
            print(f"\nResults for '{q}':")
            for r in recs:
                print(f" -> {r['book']['title']} by {r['book']['author']} (Match: {r['match_score']}%)")
        elif choice == "3":
            rev = input("Paste review text: ").strip()
            res = sentiment_analyzer.analyze_text(rev)
            print("\nSentiment Results:", res)
        elif choice == "4":
            for b in recommender.get_catalog():
                print(f"[{b['book_id']}] {b['title']} by {b['author']}")
    except KeyboardInterrupt:
        print("\nExiting CLI. Goodbye!")

if __name__ == "__main__":
    main()
