from flask import Flask
from models.book import db
from routes.books_routes import books_bp
from routes.chatbot_routes import chatbot_bp
from database import get_database_uri

app = Flask(__name__)

# Config
app.config['SQLALCHEMY_DATABASE_URI'] = get_database_uri()
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Init DB
db.init_app(app)

with app.app_context():
    db.create_all()

# Register Blueprints
app.register_blueprint(books_bp, url_prefix='/books')
app.register_blueprint(chatbot_bp, url_prefix='/chatbot')

if __name__ == '__main__':
    app.run(debug=True)