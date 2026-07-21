"""
Dataset Generator for Goodreads Book Recommendation Engine
Generates realistic sample Goodreads books dataset (books.csv) and user reviews dataset (user_reviews.csv)
for immediate out-of-the-box operation and testing.
"""

import os
import csv
import random

def generate_goodreads_dataset(output_dir="data"):
    """Generates synthetic Goodreads dataset CSVs if they do not exist."""
    os.makedirs(output_dir, exist_ok=True)
    
    books_file = os.path.join(output_dir, "books.csv")
    reviews_file = os.path.join(output_dir, "user_reviews.csv")

    # Sample curated books with rich explicit metadata
    raw_books = [
        # Sci-Fi / Cyberpunk / Space Opera
        {
            "book_id": "B001",
            "title": "Dune",
            "author": "Frank Herbert",
            "genres": "Science Fiction, Fantasy, Classic, Space Opera",
            "average_rating": 4.27,
            "ratings_count": 1250000,
            "text_reviews_count": 45000,
            "num_pages": 688,
            "publication_year": 1965,
            "publisher": "Chilton Books",
            "synopsis": "Set on the desert planet Arrakis, Dune is the story of Paul Atreides, heir to a noble family in a complex empire where spice is the ultimate currency. A masterpiece of political intrigue, ecology, and destiny."
        },
        {
            "book_id": "B002",
            "title": "Neuromancer",
            "author": "William Gibson",
            "genres": "Science Fiction, Cyberpunk, Dystopian",
            "average_rating": 3.89,
            "ratings_count": 310000,
            "text_reviews_count": 12000,
            "num_pages": 271,
            "publication_year": 1984,
            "publisher": "Ace Books",
            "synopsis": "Case was the freshest cowboy on the matrix until he double-crossed the wrong people. High-tech cyberpunk thriller exploring artificial intelligence, cyberspace, and corporate dominance."
        },
        {
            "book_id": "B003",
            "title": "Project Hail Mary",
            "author": "Andy Weir",
            "genres": "Science Fiction, Space Opera, Thriller",
            "average_rating": 4.51,
            "ratings_count": 450000,
            "text_reviews_count": 52000,
            "num_pages": 496,
            "publication_year": 2021,
            "publisher": "Ballantine Books",
            "synopsis": "Ryland Grace is the sole survivor on a desperate, last-chance mission to save humanity from an extinction-level solar crisis. Science-heavy, humorous, and heartwarming interstellar adventure."
        },
        {
            "book_id": "B004",
            "title": "The Three-Body Problem",
            "author": "Cixin Liu",
            "genres": "Science Fiction, Hard Sci-Fi, Alien Invasion",
            "average_rating": 4.08,
            "ratings_count": 280000,
            "text_reviews_count": 24000,
            "num_pages": 399,
            "publication_year": 2008,
            "publisher": "Tor Books",
            "synopsis": "Set against the backdrop of China's Cultural Revolution, a secret military project sends signals into space, contacting an alien civilization on the brink of destruction."
        },
        {
            "book_id": "B005",
            "title": "Foundation",
            "author": "Isaac Asimov",
            "genres": "Science Fiction, Space Opera, Classic",
            "average_rating": 4.16,
            "ratings_count": 510000,
            "text_reviews_count": 16500,
            "num_pages": 255,
            "publication_year": 1951,
            "publisher": "Gnome Press",
            "synopsis": "Psychohistorian Hari Seldon foresees the fall of the Galactic Empire and creates the Foundation to preserve human knowledge across millenniums of darkness."
        },
        
        # Fantasy & Mythology
        {
            "book_id": "B006",
            "title": "The Name of the Wind",
            "author": "Patrick Rothfuss",
            "genres": "Fantasy, High Fantasy, Epic, Magic",
            "average_rating": 4.52,
            "ratings_count": 820000,
            "text_reviews_count": 48000,
            "num_pages": 662,
            "publication_year": 2007,
            "publisher": "DAW Books",
            "synopsis": "Told in Kvothe's own voice, this is the story of a magically gifted young man who grows to become the most notorious wizard his world has ever seen."
        },
        {
            "book_id": "B007",
            "title": "The Way of Kings",
            "author": "Brandon Sanderson",
            "genres": "Fantasy, Epic Fantasy, High Fantasy",
            "average_rating": 4.65,
            "ratings_count": 410000,
            "text_reviews_count": 31000,
            "num_pages": 1007,
            "publication_year": 2010,
            "publisher": "Tor Books",
            "synopsis": "Roshar is a world of stones and storms. An epic fantasy masterpiece following Kaladin, Shallan, and Dalinar as ancient magic resurfaces."
        },
        {
            "book_id": "B008",
            "title": "Circe",
            "author": "Madeline Miller",
            "genres": "Fantasy, Historical Fiction, Mythology",
            "average_rating": 4.25,
            "ratings_count": 780000,
            "text_reviews_count": 65000,
            "num_pages": 393,
            "publication_year": 2018,
            "publisher": "Little, Brown and Company",
            "synopsis": "In the house of Helios, god of the sun, a daughter is born. Circe possesses magical witch powers and weaves her own destiny among gods and mortals."
        },
        {
            "book_id": "B009",
            "title": "The Hobbit",
            "author": "J.R.R. Tolkien",
            "genres": "Fantasy, Classic, High Fantasy, Adventure",
            "average_rating": 4.29,
            "ratings_count": 3500000,
            "text_reviews_count": 62000,
            "num_pages": 366,
            "publication_year": 1937,
            "publisher": "George Allen & Unwin",
            "synopsis": "Bilbo Baggins is a hobbit who enjoys a comfortable life. His contentment is disturbed when Gandalf and thirteen dwarves arrive to reclaim their dragon-guarded treasure."
        },
        {
            "book_id": "B010",
            "title": "A Game of Thrones",
            "author": "George R.R. Martin",
            "genres": "Fantasy, Epic Fantasy, Politics, Dark Fantasy",
            "average_rating": 4.44,
            "ratings_count": 2300000,
            "text_reviews_count": 59000,
            "num_pages": 835,
            "publication_year": 1996,
            "publisher": "Bantam Spectra",
            "synopsis": "Summers span decades. Winters can last a lifetime. The struggle for the Iron Throne begins as noble houses conspire, betray, and battle in Westeros."
        },

        # Mystery, Thriller & Suspense
        {
            "book_id": "B011",
            "title": "Gone Girl",
            "author": "Gillian Flynn",
            "genres": "Thriller, Mystery, Psychological Thriller, Crime",
            "average_rating": 4.12,
            "ratings_count": 2700000,
            "text_reviews_count": 115000,
            "num_pages": 432,
            "publication_year": 2012,
            "publisher": "Crown Publishing",
            "synopsis": "On their fifth wedding anniversary, Amy Dunne vanishes. Under mounting pressure from police and media, Nick Dunne's golden boy facade crumbles into dark deceit."
        },
        {
            "book_id": "B012",
            "title": "The Silent Patient",
            "author": "Alex Michaelides",
            "genres": "Thriller, Psychological Thriller, Mystery",
            "average_rating": 4.18,
            "ratings_count": 1400000,
            "text_reviews_count": 128000,
            "num_pages": 325,
            "publication_year": 2019,
            "publisher": "Celadon Books",
            "synopsis": "Alicia Berenson's life is seemingly perfect. One evening she shoots her husband five times in the face, and then never speaks another word."
        },
        {
            "book_id": "B013",
            "title": "The Da Vinci Code",
            "author": "Dan Brown",
            "genres": "Mystery, Thriller, Historical Fiction, Crime",
            "average_rating": 3.91,
            "ratings_count": 2100000,
            "text_reviews_count": 51000,
            "num_pages": 489,
            "publication_year": 2003,
            "publisher": "Doubleday",
            "synopsis": "Symbologist Robert Langdon and cryptologist Sophie Neveu unravel a murder inside the Louvre that leads to a secret society and historical conspiracy."
        },
        {
            "book_id": "B014",
            "title": "And Then There Were None",
            "author": "Agatha Christie",
            "genres": "Mystery, Crime, Classic, Thriller",
            "average_rating": 4.28,
            "ratings_count": 1100000,
            "text_reviews_count": 46000,
            "num_pages": 272,
            "publication_year": 1939,
            "publisher": "Collins Crime Club",
            "synopsis": "Ten strangers are invited to an isolated island mansion off the Devon coast. One by one, they are killed according to a sinister nursery rhyme."
        },

        # Literary Fiction, Contemporary & Classics
        {
            "book_id": "B015",
            "title": "1984",
            "author": "George Orwell",
            "genres": "Classics, Dystopian, Science Fiction, Politics",
            "average_rating": 4.19,
            "ratings_count": 4200000,
            "text_reviews_count": 105000,
            "num_pages": 328,
            "publication_year": 1949,
            "publisher": "Secker & Warburg",
            "synopsis": "Winston Smith rewrites history for the Ministry of Truth. Big Brother watches every move in a totalitarian regime where independent thought is a crime."
        },
        {
            "book_id": "B016",
            "title": "To Kill a Mockingbird",
            "author": "Harper Lee",
            "genres": "Classics, Historical Fiction, Drama",
            "average_rating": 4.26,
            "ratings_count": 5600000,
            "text_reviews_count": 110000,
            "num_pages": 281,
            "publication_year": 1960,
            "publisher": "J. B. Lippincott & Co.",
            "synopsis": "Scout Finch grows up in Maycomb, Alabama, as her attorney father Atticus Finch defends a Black man unjustly accused of a terrible crime."
        },
        {
            "book_id": "B017",
            "title": "The Great Gatsby",
            "author": "F. Scott Fitzgerald",
            "genres": "Classics, Romance, Literary Fiction",
            "average_rating": 3.93,
            "ratings_count": 4800000,
            "text_reviews_count": 89000,
            "num_pages": 180,
            "publication_year": 1925,
            "publisher": "Charles Scribner's Sons",
            "synopsis": "Jay Gatsby's lavish Long Island parties conceal his obsession with Daisy Buchanan in this Jazz Age tale of wealth, love, and the American Dream."
        },
        {
            "book_id": "B018",
            "title": "The Midnight Library",
            "author": "Matt Haig",
            "genres": "Contemporary, Fantasy, Mental Health, Fiction",
            "average_rating": 4.02,
            "ratings_count": 1450000,
            "text_reviews_count": 135000,
            "num_pages": 304,
            "publication_year": 2020,
            "publisher": "Viking",
            "synopsis": "Between life and death there is a library containing infinite books, each telling the story of the life Nora Seed could have lived had she made different choices."
        },
        {
            "book_id": "B019",
            "title": "Klara and the Sun",
            "author": "Kazuo Ishiguro",
            "genres": "Literary Fiction, Science Fiction, Dystopian",
            "average_rating": 3.76,
            "ratings_count": 320000,
            "text_reviews_count": 39000,
            "num_pages": 303,
            "publication_year": 2021,
            "publisher": "Faber and Faber",
            "synopsis": "Klara, an Artificial Friend with outstanding observational qualities, observes the behavior of shoppers and waits for a customer to choose her."
        },
        {
            "book_id": "B020",
            "title": "Atomic Habits",
            "author": "James Clear",
            "genres": "Nonfiction, Self Help, Psychology, Productivity",
            "average_rating": 4.37,
            "ratings_count": 1800000,
            "text_reviews_count": 120000,
            "num_pages": 320,
            "publication_year": 2018,
            "publisher": "Avery",
            "synopsis": "Tiny changes lead to remarkable results. A practical framework for improving every day through habit formation, behavior change, and mastery."
        },
        {
            "book_id": "B021",
            "title": "Sapiens: A Brief History of Humankind",
            "author": "Yuval Noah Harari",
            "genres": "Nonfiction, History, Anthropology, Science",
            "average_rating": 4.36,
            "ratings_count": 1600000,
            "text_reviews_count": 78000,
            "num_pages": 443,
            "publication_year": 2011,
            "publisher": "Harvill Secker",
            "synopsis": "Explores how Homo sapiens conquered the planet through cognitive, agricultural, and scientific revolutions, challenging standard views of human history."
        },
        {
            "book_id": "B022",
            "title": "Thinking, Fast and Slow",
            "author": "Daniel Kahneman",
            "genres": "Nonfiction, Psychology, Science, Behavioral Economics",
            "average_rating": 4.18,
            "ratings_count": 480000,
            "text_reviews_count": 21000,
            "num_pages": 499,
            "publication_year": 2011,
            "publisher": "Farrar, Straus and Giroux",
            "synopsis": "Nobel laureate Daniel Kahneman takes us on a tour of the mind, explaining the two systems that drive how we think: System 1 (fast, intuitive) and System 2 (slow, deliberate)."
        }
    ]

    # Write books.csv
    fieldnames_books = [
        "book_id", "title", "author", "genres", "average_rating", 
        "ratings_count", "text_reviews_count", "num_pages", "publication_year", 
        "publisher", "synopsis"
    ]
    
    with open(books_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames_books)
        writer.writeheader()
        writer.writerows(raw_books)

    # Synthetic review templates with strong positive, neutral, and negative sentiment text
    review_templates = {
        "positive": [
            "An absolute masterpiece! {title} completely captivated me from the very first page. {author}'s writing is brilliant, deeply moving, and unforgettable.",
            "I could not put this book down! The world-building and character development in {title} are top notch. Highly recommended to everyone who loves {genre}!",
            "Phenomenal read! The plot twists were astonishing and emotional. {author} delivers a breathtaking story that stays with you long after reading.",
            "Five stars without question. {title} is rich, atmospheric, and exquisitely crafted. A triumphant work of genius!",
            "Fascinating concepts, thrilling pace, and incredible depth. Easily one of the best books I have read this year!"
        ],
        "neutral": [
            "An interesting read overall. {title} has some great moments, though the pacing slowed down significantly in the middle chapters.",
            "Decent story with solid writing by {author}. While it had good ideas, it felt somewhat predictable at times.",
            "A solid 3-star book. The world-building in {title} is detailed, but I didn't connect strongly with the main characters.",
            "Fairly enjoyable, though not mind-blowing. Good if you like {genre}, but don't expect groundbreaking surprises.",
            "Read this for book club. Had some insightful themes and interesting discussions, but average execution."
        ],
        "negative": [
            "Extremely disappointing. {title} failed to live up to the hype. The pacing was painfully slow and the dialogue felt flat.",
            "I struggled to finish this book. The characters were unlikable and {author}'s style was overly tedious and confusing.",
            "Not for me at all. {title} had so much potential, but turned into a frustrating and predictable letdown.",
            "Boring, repetitive, and poorly paced. I expected much more from a book with such a high rating.",
            "Tiresome read. The plot holes were hard to ignore, and the ending felt rushed and unsatisfying."
        ]
    }

    # Generate user_reviews.csv
    reviews = []
    review_id_counter = 1000

    # Ensure each book gets 8 to 15 realistic user reviews across positive, neutral, negative profiles
    for book in raw_books:
        b_id = book["book_id"]
        title = book["title"]
        author = book["author"]
        primary_genre = book["genres"].split(",")[0].strip()
        avg_rating = book["average_rating"]

        # Determine proportion based on rating
        if avg_rating >= 4.4:
            weights = [0.75, 0.20, 0.05] # Pos, Neu, Neg
        elif avg_rating >= 4.1:
            weights = [0.60, 0.30, 0.10]
        else:
            weights = [0.45, 0.35, 0.20]

        num_reviews = random.randint(8, 14)
        for _ in range(num_reviews):
            sentiment_type = random.choices(["positive", "neutral", "negative"], weights=weights)[0]
            template = random.choice(review_templates[sentiment_type])
            text = template.format(title=title, author=author, genre=primary_genre)
            
            if sentiment_type == "positive":
                rating = random.choice([4, 5, 5])
            elif sentiment_type == "neutral":
                rating = random.choice([3, 3, 4])
            else:
                rating = random.choice([1, 2, 2])

            user_id = f"U{random.randint(100, 999)}"
            review_id_counter += 1

            reviews.append({
                "review_id": f"R{review_id_counter}",
                "user_id": user_id,
                "book_id": b_id,
                "rating": rating,
                "review_text": text,
                "date_added": f"2025-0{random.randint(1,9)}-{random.randint(10,28)}"
            })

    fieldnames_reviews = ["review_id", "user_id", "book_id", "rating", "review_text", "date_added"]
    with open(reviews_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames_reviews)
        writer.writeheader()
        writer.writerows(reviews)

    print(f"[DatasetGenerator] Created synthetic dataset: {len(raw_books)} books, {len(reviews)} user reviews in '{output_dir}'.")
    return books_file, reviews_file

if __name__ == "__main__":
    generate_goodreads_dataset()
