import sys
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from pymongo.errors import ConnectionFailure

def init_atlas_db(connection_string, db_name):
    """
    Initializes a connection to MongoDB Atlas.
    """
    # Atlas typically requires the Stable API version
    # This ensures your code stays compatible even as Atlas updates
    api_version = ServerApi('1')

    try:
        # Initialize the client with the Atlas SRV URI
        client = MongoClient(connection_string, server_api=api_version)
        
        # Verify the connection
        client.admin.command('ping')
        print(f"✅ Connected to Atlas Database: {db_name}")
        
        return client[db_name]

    except ConnectionFailure as e:
        print(f"❌ Atlas connection failed. Check your IP Whitelist or Credentials: {e}")
        sys.exit(1)

# --- Configuration ---
# Your URI will look like: mongodb+srv://<user>:<password>@cluster.xxxx.mongodb.net/

DB_NAME = "whatvasu_db_user"
"mongodb+srv://whatvasu_db_user:vasu970152@cluster0.wjh6zgj.mongodb.net/?appName=Cluster0"
ATLAS_URI = f

db = init_atlas_db(ATLAS_URI, DB_NAME)