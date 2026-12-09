from app.database import connect

ABOUT_PHRASES = (
    "about this project", "about this app", "about this application",
    "about the project", "about the app",
    "what is this project", "what is this app", "what is this application",
    "what does this project", "what does this app",
    "what is ai data detective", "what can i ask", "what can you do",
    "what data do you have", "what data is in", "what data does",
    "where does the data come from", "where is the data from",
    "how was the data collected", "how is the data collected",
)

TABLES = ("Customer", "Invoice", "Track", "Album", "Artist", "Genre")


def is_about_question(question):
    text = " ".join(question.lower().replace("?", " ").split())
    return any(phrase in text for phrase in ABOUT_PHRASES)


def question_groups(first_year, last_year):
    return [
        {
            "heading": "Customers",
            "questions": [
                "How many customers are there?",
                "Which countries do our customers come from?",
                "How many customers are in each country?",
                "Who are the top 10 customers by total spending?",
                "Which customers have no phone number?",
                "Which customers have never made a purchase?",
                "Which customers work for a company?",
                "How many customers does each support representative have?",
            ],
        },
        {
            "heading": "Sales and revenue",
            "questions": [
                "What is the total revenue?",
                "What is the average invoice total?",
                "What was the revenue for each year?",
                f"What was the revenue in {last_year}?",
                f"What was the monthly revenue in {first_year}?",
                "Which 5 countries have the most revenue?",
                "Which 5 cities have the most revenue?",
                "Which is the largest invoice, and who bought it?",
                "How many invoices were issued each year?",
                "What is the average spending per customer?",
            ],
        },
        {
            "heading": "Music catalogue",
            "questions": [
                "How many tracks are in the database?",
                "Which are the 10 longest tracks?",
                "Which are the 10 shortest tracks?",
                "How many tracks are in each media type?",
                "Which tracks cost more than 0.99?",
                "Which tracks have no composer listed?",
                "What is the average track length in minutes?",
            ],
        },
        {
            "heading": "Genres, artists and albums",
            "questions": [
                "Which 5 genres earned the most revenue?",
                "How many tracks are in each genre?",
                "Which genre earned the most revenue in each country?",
                "Which 5 artists have the most tracks?",
                "Which 5 artists earned the most revenue?",
                "What are the 5 best-selling albums by revenue?",
                "Which albums have the most tracks?",
                "Which tracks have been bought the most times?",
            ],
        },
        {
            "heading": "Employees and playlists",
            "questions": [
                "How many employees are there, and what are their job titles?",
                "Who reports to whom in the company?",
                "Which employee supports the customers who spent the most?",
                "How many playlists are there?",
                "Which playlists have the most tracks?",
            ],
        },
        {
            "heading": "Comparisons",
            "questions": [
                f"How did revenue change from {first_year} to {last_year}?",
                "Which countries spent more than the average country?",
                "Which genres earned more than 100 in revenue?",
            ],
        },
    ]


def build_about():
    connection = connect()
    try:
        counts = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in TABLES
        }
        first, last = connection.execute(
            "SELECT MIN(InvoiceDate), MAX(InvoiceDate) FROM Invoice"
        ).fetchone()
    finally:
        connection.close()

    return {
        "kind": "about",
        "title": "About AI Data Detective",
        "sections": [
            {
                "heading": "What is this?",
                "text": "AI Data Detective lets you ask questions about a music "
                "store's sales in plain English. You don't need to know SQL.",
            },
            {
                "heading": "What data does it contain?",
                "text": "The Chinook sample database: a fictional digital music "
                "store with customers, invoices, tracks, albums, artists and genres.",
                "items": [
                    f"{counts['Customer']:,} customers",
                    f"{counts['Invoice']:,} invoices, dated {str(first)[:10]} "
                    f"to {str(last)[:10]}",
                    f"{counts['Track']:,} tracks on {counts['Album']:,} albums "
                    f"by {counts['Artist']:,} artists, in {counts['Genre']:,} genres",
                ],
            },
            {
                "heading": "Where does the data come from?",
                "text": "It's the open Chinook sample database (SQLite version), "
                "downloaded from its public GitHub repository, lerocha/chinook-database. "
                "The data is fictional. These are not real people or real sales, "
                "and nothing was collected from real users.",
            },
            {
                "heading": "How does it answer?",
                "items": [
                    "An AI model (Google Gemini) turns your question into a database query.",
                    "My own code checks that the query is one safe, read-only SELECT "
                    "on approved tables.",
                    "The database runs it with time and row limits, and the numbers "
                    "come from the database, not from the AI.",
                    "Click 'Show how this was calculated' under any answer to see "
                    "the query that was used.",
                ],
            },
            {
                "heading": "Current limits",
                "items": [
                    "The AI can misread a question. Check important answers.",
                    "Vague questions may be guessed, because it doesn't ask for "
                    "clarification reliably yet.",
                    "There are no view counts, ratings or favourites in this "
                    "data, so questions about 'most viewed' or 'favourite' songs "
                    "can't be answered.",
                    "No charts, follow-up memory or user accounts yet.",
                    "Questions about 'last year' use today's date, but the sales "
                    "data is older, so name the years you mean.",
                ],
            },
        ],
        "question_groups": question_groups(str(first)[:4], str(last)[:4]),
    }