import os
import math
from datetime import datetime
from pymongo import MongoClient
from bson.objectid import ObjectId
from dotenv import load_dotenv
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import certifi

# Load environment variables
load_dotenv()

# Setup MongoDB Connection
MONGO_URI = "mongodb+srv://whatvasu_db_user:vasu970152@cluster0.wjh6zgj.mongodb.net/?appName=Cluster0"
client = MongoClient(MONGO_URI, connect=False, tlsCAFile=certifi.where())
db = client['polling_db']

# Collections
users_collection = db['users']
topics_collection = db['topics']
votes_collection = db['votes']
results_collection = db['results']

# ----------------- User Model ----------------- #
class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.username = user_data.get('username')
        self.email = user_data.get('email')
        self.role = user_data.get('role', 'User')

    @staticmethod
    def get_by_id(user_id):
        user_data = users_collection.find_one({"_id": ObjectId(user_id)})
        if user_data:
            return User(user_data)
        return None

    @staticmethod
    def get_by_username(username):
        user_data = users_collection.find_one({"username": username})
        if user_data:
            return User(user_data), user_data.get('password_hash')
        return None, None

    @staticmethod
    def create(username, email, password, role='User'):
        if users_collection.find_one({"username": username}):
            return False
        password_hash = generate_password_hash(password)
        user_data = {
            "username": username,
            "email": email,
            "password_hash": password_hash,
            "registration_date": datetime.utcnow(),
            "role": role
        }
        users_collection.insert_one(user_data)
        return True

# ----------------- Topic Model ----------------- #
class Topic:
    @staticmethod
    def create(title, description, created_by_id):
        topic_data = {
            "title": title,
            "description": description,
            "created_date": datetime.utcnow(),
            "active_status": True,
            "created_by": ObjectId(created_by_id)
        }
        result = topics_collection.insert_one(topic_data)
        # Initialize result document for this topic
        results_collection.insert_one({
            "topic_id": result.inserted_id,
            "total_votes": 0,
            "yes_count": 0,
            "no_count": 0,
            "mixed_count": 0,
            "volatility_index": 0.0,
            "calculation_date": datetime.utcnow()
        })
        return result.inserted_id

    @staticmethod
    def get_all(active_only=False):
        query = {"active_status": True} if active_only else {}
        return list(topics_collection.find(query).sort("created_date", -1))

    @staticmethod
    def get_by_id(topic_id):
        return topics_collection.find_one({"_id": ObjectId(topic_id)})
    
    @staticmethod
    def deactivate(topic_id):
        topics_collection.update_one({"_id": ObjectId(topic_id)}, {"$set": {"active_status": False}})

# ----------------- Voting & Logic ----------------- #
class Vote:
    @staticmethod
    def cast_vote(user_id, topic_id, vote_type):
        if vote_type not in ['Yes', 'No', 'Mixed']:
            raise ValueError("Invalid vote type")
        
        # Check if user already voted on this topic
        if votes_collection.find_one({"user_id": ObjectId(user_id), "topic_id": ObjectId(topic_id)}):
            return False, "User already voted"

        vote_data = {
            "user_id": ObjectId(user_id),
            "topic_id": ObjectId(topic_id),
            "vote_type": vote_type,
            "vote_timestamp": datetime.utcnow()
        }
        votes_collection.insert_one(vote_data)
        
        # Update results and calculate volatility index
        update_field = f"{vote_type.lower()}_count"
        
        results_collection.update_one(
            {"topic_id": ObjectId(topic_id)},
            {"$inc": {"total_votes": 1, update_field: 1}}
        )
        
        # Recalculate Volatility Index
        Vote.update_volatility_index(topic_id)
        
        return True, "Vote cast successfully"

    @staticmethod
    def update_volatility_index(topic_id):
        result = results_collection.find_one({"topic_id": ObjectId(topic_id)})
        if not result:
            return
        
        total = result['total_votes']
        if total == 0:
            return
            
        yes_prop = result['yes_count'] / total
        no_prop = result['no_count'] / total
        mixed_prop = result['mixed_count'] / total
        
        vi = calculate_volatility_index(yes_prop, no_prop, mixed_prop)
        
        results_collection.update_one(
            {"topic_id": ObjectId(topic_id)},
            {"$set": {
                "volatility_index": vi,
                "calculation_date": datetime.utcnow()
            }}
        )

    @staticmethod
    def get_results(topic_id):
        result = results_collection.find_one({"topic_id": ObjectId(topic_id)})
        if result:
            vi = result.get('volatility_index', 0)
            status = get_volatility_status(vi)
            result['status'] = status
            return result
        return None

# ----------------- Math Logic ----------------- #
def calculate_volatility_index(p_yes, p_no, p_mixed):
    """
    Calculate the Volatility Index using the entropy formula:
    VI = - Σ (p_i * log2(p_i))
    Since log2(3) ≈ 1.58 is the max possible entropy for 3 categories,
    we normalize it by dividing by log2(3) to keep it between 0.0 and 1.0.
    """
    vi = 0.0
    for p in [p_yes, p_no, p_mixed]:
        if p > 0:
            vi -= (p * math.log2(p))
            
    # Normalize the index (Optional but makes the 0-1 scale fit mathematically)
    # Maximum entropy for 3 classes is log2(3) = 1.58496
    # VI_normalized = vi / math.log2(3)
    # The prompt sets boundaries 0.0-1.0 so we'll normalize it so it falls neatly within that range
    vi_normalized = vi / math.log2(3) if vi > 0 else 0.0
    
    return round(vi_normalized, 4)

def get_volatility_status(vi):
    if vi <= 0.3:
        return "Low volatility (strong consensus)"
    elif vi <= 0.7:
        return "Moderate volatility (divided opinions)"
    else:
        return "High volatility (polarised views)"
