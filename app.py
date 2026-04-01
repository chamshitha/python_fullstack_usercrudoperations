# from the Flask framework, we import the Flask class to create our application instance, g to store and access data during the request lifecycle, redirect to redirect users to different routes, render_template to render HTML templates, request to access incoming request data, and url_for to generate URLs for our routes.
from flask import Flask, g, redirect, render_template, request, url_for, abort
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / 'database.db'

app = Flask(__name__)

# This function is responsible for establishing a connection to the SQLite database. It checks if a connection already exists in the Flask's g object (which is used to store data during the request lifecycle). If not, it creates a new connection to the database and sets the row factory to sqlite3.Row, allowing us to access columns by name.
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

# This function is registered as a teardown function for the Flask application context. It ensures that the database connection is properly closed after each request. If a database connection exists in the g object, it is closed to free up resources.
@app.teardown_appcontext
def close_db(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    db.execute(
        '''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL
            
        )
        '''
    )
    db.commit()
    
@app.route('/')
def index():
    db = get_db()
    books = db.execute('SELECT * FROM books').fetchall()
    return render_template('index.html', books=books)

@app.route("/books/<int:book_id>")
def  fetch_book(book_id):
    db = get_db()
    book = db.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    
    if book is None:
        abort(404)
    
    return {
        'id': book['id'],
        'title': book['title'],
        'author': book['author']
    }

@app.route("/books/new", methods=['GET', 'POST'])

def create_book():
    if request.method == 'POST':
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        
        if title and author:
            db = get_db()
            db.execute(
                "INSERT INTO books (title, author) VALUES (?, ?)",
                (title, author)
            )
            db.commit()
            return redirect(url_for('index'))
        
        return render_template(
            "book_form.html",
            mode="create",
            book={"title": title, "author": author},
            
        )
    
    return render_template(
        "book_form.html",
        mode="create",
        book={"title": "", "author": ""},
        
        

        error=None
    )

@app.route("/books/<int:book_id>/edit", methods=['GET', 'POST'])
def edit_book(book_id):
    db = get_db()
    book = db.execute(
        'SELECT * FROM books WHERE id = ?',
        (book_id,)
    ).fetchone()
    
    if book is None:
        return redirect(url_for('index'))
    
    if request.method =="POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip() 
        
        if title and author:
            db.execute(
                "UPDATE books SET title = ?, author = ? WHERE id = ?",
                (title, author, book_id)
            )
            db.commit()
            return redirect(url_for('index'))
        
        return render_template(
            "book_form.html",
            mode="edit",
            book={"title": title, "author": author},
            error="Both title and author are required."
        )
        
    return render_template(
        "book_form.html",
        mode="edit",
        book={"title": book['title'], "author": book['author']},
        error=None
    )

@app.route("/books/<int:book_id>/delete", methods=['POST'])
def delete_book(book_id):
    db = get_db()
    db.execute('DELETE FROM books WHERE id = ?', (book_id,))
    db.commit()
    return redirect(url_for('index'))

if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=True)    
