import os
import sys
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from pymongo.errors import OperationFailure
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash
from datetime import datetime
import certifi

# Load environment variables
load_dotenv()

MONGO_URI = "mongodb+srv://whatvasu_db_user:vasu970152@cluster0.wjh6zgj.mongodb.net/?appName=Cluster0"
client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())
db = client['polling_db']

def create_admin():
    print("--- Create Admin User ---")
    username = input("Enter admin username: ")
    email = input("Enter admin email: ")
    password = input("Enter admin password: ")

    users_collection = db['users']
    
    # Check if user exists
    existing_user = users_collection.find_one({"username": username})
    if existing_user:
        print(f"\nUser '{username}' already exists.")
        make_admin = input("Do you want to promote this user to Admin? (y/n): ")
        if make_admin.lower() == 'y':
            users_collection.update_one({"username": username}, {"$set": {"role": "Admin"}})
            print(f"User '{username}' has been promoted to Admin!")
        else:
            print("Operation cancelled.")
        return

    # Create new admin user
    password_hash = generate_password_hash(password)
    user_data = {
        "username": username,
        "email": email,
        "password_hash": password_hash,
        "registration_date": datetime.utcnow(),
        "role": "Admin"
    }
    
    users_collection.insert_one(user_data)
    print(f"\nSuccess! Admin user '{username}' has been created.")
    print("You can now start your app and log in with these credentials.")

if __name__ == "__main__":
    create_admin()