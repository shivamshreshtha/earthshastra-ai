from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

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

@app.route('/')
def home():
    return {
        "message": "Earthshastra AI Backend Running"
    }

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    app.run(debug=True)