from flask import Flask, g, redirect, render_template, request, url_for, abort
import sqlite3
from pathlib import Path

# ------------------ Configuration ------------------
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "database.db"

app = Flask(__name__)

# ------------------ Database Functions ------------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL
        )
    """)
    db.commit()

# ------------------ Routes ------------------
@app.route("/")
def index():
    db = get_db()
    books = db.execute("SELECT * FROM books").fetchall()
    return render_template("index.html", books=books)


@app.route("/books/<int:book_id>")
def fetch_book(book_id):
    db = get_db()
    book = db.execute(
        "SELECT * FROM books WHERE id = ?",
        (book_id,)
    ).fetchone()

    if book is None:
        abort(404)

    return {
        "id": book["id"],
        "title": book["title"],
        "author": book["author"]
    }


@app.route("/books/new", methods=["GET", "POST"])
def create_book():
    title = ""
    author = ""
    error = None

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()

        if not title or not author:
            error = "Both title and author are required."
        else:
            db = get_db()
            db.execute(
                "INSERT INTO books (title, author) VALUES (?, ?)",
                (title, author)
            )
            db.commit()
            return redirect(url_for("index"))

    return render_template(
        "book_form.html",
        mode="Create",
        book={"title": title, "author": author},
        error=error
    )

# ------------------ Run App ------------------
if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=True)