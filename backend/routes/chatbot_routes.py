from flask import Blueprint, request, jsonify
import google.generativeai as genai
import os
from dotenv import load_dotenv
from models.book import Book


load_dotenv()

chatbot_bp = Blueprint('chatbot', __name__)

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Use gemini-2.5-flash (recommended for April 2026)
model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    generation_config={
        "temperature": 0.7,
        "max_output_tokens": 800,
    },
    safety_settings=[
        {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    ]
)


# Helper function to get all books as context for Gemini
def get_books_context():
    books = Book.query.all()
    if not books:
        return "No books are available in the database yet."

    context = "Here is the full list of books currently in the database:\n\n"
    for book in books:
        context += f"- ID: {book.id_book}\n"
        context += f"- Title: {book.title}\n"
        context += f"  Author: {book.author or 'Unknown'}\n"
        context += f"  Genre: {book.category or 'Not specified'}\n"
        context += f"  Year: {book.publication_year or 'N/A'}\n"
        if hasattr(book, 'description') and book.description:
            short_desc = book.description[:180] + ("..." if len(book.description) > 180 else "")
            context += f"  Description: {short_desc}\n"
        context += "\n"
    return context


@chatbot_bp.route('/', methods=['POST'])
def chatbot():
    data = request.get_json()
    user_message = data.get('message', '').strip()

    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    try:
        # Fetch current books from database
        books_context = get_books_context()

        # Strong system prompt for accurate book recommendations
        system_prompt = f"""You are a friendly and knowledgeable book recommendation assistant.

{books_context}

Rules:
- Always recommend books **only from the list above** when possible.
- Base your suggestions on id, genre, author, mood, topic, or user preferences.
- If no good match exists in the database, say so honestly and give a short general suggestion.
- Mention the exact title and author when recommending a book.
- Keep responses engaging, concise, and natural.
- You can also answer general questions about books or reading.

User message: {user_message}
"""

        response = model.generate_content(system_prompt)

        return jsonify({
            "reply": response.text.strip(),
            "success": True
        })

    except Exception as e:
        error_str = str(e).lower()
        if "429" in error_str or "quota" in error_str:
            return jsonify({
                "error": "Rate limit reached",
                "details": "Gemini free tier quota exceeded. Please wait a minute and try again."
            }), 429

        return jsonify({
            "error": "Gemini error",
            "details": str(e)
        }), 500