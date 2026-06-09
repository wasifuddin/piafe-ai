import os
from pymongo import MongoClient
import certifi
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/piafe")
client = None
db = None

def get_connection():
    global client, db
    if client is None:
        client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())
        db = client.get_default_database() if client.get_default_database().name else client['piafe']
    return db

def init_db():
    database = get_connection()
    # MongoDB creates collections lazily, but we can set up an active model if not exists
    if database.model_versions.count_documents({}) == 0:
        database.model_versions.insert_one({
            "model_name": "Room Classifier",
            "version_number": "v1.0.0",
            "framework": "TensorFlow",
            "accuracy_score": None,
            "is_active": 1
        })
