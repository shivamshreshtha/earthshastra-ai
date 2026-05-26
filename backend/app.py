from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from pathlib import Path
import os

from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from openai import OpenAI

# Load .env file correctly
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)



# Flask App
app = Flask(__name__)
UPLOAD_FOLDER = 'backend/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
CORS(app)

# OpenRouter Client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///earthshastra.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Product Model
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300))
    price = db.Column(db.Integer)
    category = db.Column(db.String(50))
    contact = db.Column(db.String(20))
    image = db.Column(db.String(300))

# Home Route
@app.route('/')
def home():
    return {
        "message": "Earthshastra AI Backend Running"
    }

# Add Product API
@app.route('/add-product', methods=['POST'])
def add_product():

    name = request.form.get('name')
    description = request.form.get('description')
    price = request.form.get('price')
    category = request.form.get('category')
    contact = request.form.get('contact')

    image = request.files.get('image')

    filename = secure_filename(image.filename)

    image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    image.save(image_path)

    new_product = Product(
        name=name,
        description=description,
        price=price,
        category=category,
        contact=contact,
        image=image_path
    )

    db.session.add(new_product)
    db.session.commit()

    return jsonify({
        "message": "Product added successfully",
        "image_path": image_path
    })

# Get Products API
@app.route('/products', methods=['GET'])
def get_products():

    products = Product.query.all()

    output = []

    for product in products:
        output.append({
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "category": product.category,
            "contact": product.contact,
            "image": product.image
        })

    return jsonify(output)

# AI Chatbot API
@app.route('/chat', methods=['POST'])
def chat():

    data = request.json

    user_message = data['message']

    completion = client.chat.completions.create(
        model="openai/gpt-3.5-turbo",
        messages=[
            {
                "role": "system",
                "content": """
                You are an AI assistant for Earthshastra, an organic farming and wellness platform connected with Art of Living.

                Your responsibilities:
                - Help users with organic farming
                - Guide users about seeds, compost, plants, and natural farming
                - Suggest eco-friendly farming methods
                - Answer in simple language
                - Be friendly and practical
                - Encourage sustainable and healthy living

                IMPORTANT:
                - Detect the user's language automatically
                - Reply in the SAME language as the user
                - Keep answers concise and useful
                """
            },
            {
                "role": "user",
                "content": user_message
            }
        ]
    )

    return jsonify({
        "reply": completion.choices[0].message.content
    })

# Main
if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)