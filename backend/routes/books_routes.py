from flask import Blueprint, jsonify, request
from models.book import Book
from models.book import db


books_bp = Blueprint('books', __name__)

@books_bp.route('/', methods=['GET'])
def get_all_books():
    books = Book.query.all()

    books_list = [{
        "title": b.title,
        "status": b.status
    } for b in books]

    return jsonify(books_list)

@books_bp.route('/<int:id_book>', methods=['GET'])
def book_details(id_book):
    book = Book.query.get(id_book)
    if not book:
        return jsonify({"error": "Book not found"}), 404
    
    book_data = {
        'id': book.id_book,
        'title': book.title,
        'author': book.author,
        'category': book.category,
        'publication_year': book.publication_year,
        'quantity_available': book.quantity_available,
        'status': book.status
    }
    
    return jsonify(book_data)

@books_bp.route('/create_book', methods=['POST'])
def add_book():
    new_book = Book (
        title=request.form.get('title'),
        author=request.form.get('author'),
        category=request.form.get('category'),
        publication_year=request.form.get('publication_year'),
        quantity_available=request.form.get('quantity_available'),
        status=request.form.get('status')    )
    
    db.session.add(new_book)
    db.session.commit()

    return "Book added successfully!"

@books_bp.route('/update_book/<int:id_book>', methods=['POST'])
def update_book(id_book):
    book = Book.query.get(id_book)

    if not book:
        return jsonify({"error": "Book not found"}), 404
    

    book.title = request.form.get('title', book.title)
    book.author = request.form.get('author', book.author)
    book.category = request.form.get('category', book.category)
    book.publication_year = request.form.get('publication_year',int( book.publication_year))
    book.quantity_available = request.form.get('quantity_available', int( book.quantity_available))
    book.status = request.form.get('status', book.status)

    db.session.commit()

    return jsonify({"message": "Book updated successfully!"})

@books_bp.route('/delete_book/<int:id_book>', methods=['POST'])
def delete_book(id_book):
    book = Book.query.get(id_book)

    if not book:
        return jsonify({"error": "Book not found"}), 404
    
    Book.query.filter_by(id_book=id_book).delete() 

    db.session.commit()

    
    return jsonify({"message": "Book deleted successfully!"})

    

    
