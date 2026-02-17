"""
This script extracts the list of distinct cryptocurrency symbols from the raw
history collection in the Mongo database and writes it as a separate collection.

Created on Tue Oct 29 17:21:00 2024

@author: Boris
"""


from pymongo import MongoClient
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# MongoDB credentials and connection details
MONGO_USERNAME = os.getenv("MONGO_USERNAME")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD")
MONGO_URI = f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}@localhost:27017/"
DATABASE = "crypto_history"
RAW_HISTORY_COLLECTION = "raw_history"
CRYPTO_LIST_COLLECTION = "crypto_list"

def update_crypto_list(mongo_uri, database, raw_collection, crypto_list_collection):
    """
    Connects to MongoDB, retrieves unique base assets from 'raw_history' collection,
    and writes them to 'crypto_list' collection with auto-incremented IDs.

    :param mongo_uri: URI of the MongoDB instance
    :param database: Database name
    :param raw_collection: Collection with historical data
    :param crypto_list_collection: Collection where unique symbols will be stored
    """
    client = MongoClient(mongo_uri)
    db = client[database]
    raw_history = db[raw_collection]
    crypto_list = db[crypto_list_collection]

    # Clear the crypto_list collection before inserting new data
    crypto_list.delete_many({})

    # Retrieve unique base assets from raw_history collection
    unique_symbols = raw_history.distinct("baseAsset")

    # Insert unique symbols with incrementing IDs
    for i, symbol in enumerate(unique_symbols, start=1):
        crypto_list.insert_one({"id": i, "symbol": symbol})

    print("Updated 'crypto_list' collection with unique cryptocurrency symbols.")

if __name__ == "__main__":
  # Run the function
  update_crypto_list(MONGO_URI, DATABASE, RAW_HISTORY_COLLECTION, CRYPTO_LIST_COLLECTION)
