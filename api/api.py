from flask import Flask, jsonify, request
from pymongo import MongoClient
from datetime import datetime, timedelta, timezone
import os

app = Flask(__name__)

# Load credentials from environment variables
API_USR = os.getenv("MONGO_USERNAME")
API_PWD = os.getenv("MONGO_PASSWORD")
DATABASE = "crypto_history"
RAW_HISTORY_COLLECTION = "raw_history"
CRYPTO_LIST_COLLECTION = "crypto_list"

MONGO_URI = f"mongodb://{API_USR}:{API_PWD}@mongodb:27017/?authSource={DATABASE}"
client = MongoClient(MONGO_URI)
db = client[DATABASE]
raw_history_collection = db[RAW_HISTORY_COLLECTION]
crypto_list_collection = db[CRYPTO_LIST_COLLECTION]

@app.route('/api/crypto_list', methods=['GET'])
def get_crypto_list():
    try:
        if crypto_list_collection is None:
            raise Exception("Database connection is not initialized")
        unique_symbols = crypto_list_collection.distinct('symbol')
        return jsonify({
            "status": "success",
            "data": unique_symbols
        }), 200
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/history', methods=['POST'])
def get_crypto_history():
    """
    API endpoint to retrieve the 1-year price history for one or more symbols.
    """
    try:
        # Parse the request JSON
        request_data = request.get_json()
        if not request_data or 'symbols' not in request_data:
            raise ValueError("The request must include a 'symbols' key with at least one symbol.")

        symbols = request_data['symbols']
        if not isinstance(symbols, list) or len(symbols) == 0:
            raise ValueError("The 'symbols' key must be a non-empty list of symbols.")

        # Define the time range for the past 1 year (in milliseconds since epoch)
        end_time = int(datetime.utcnow().timestamp() * 1000)  # Current time in ms
        start_time = int((datetime.utcnow() - timedelta(days=365)).timestamp() * 1000)  # 1 year ago in ms

        # Query the database for each symbol
        result = {}
        for symbol in symbols:
            # Fetch data for the current symbol
            data = list(raw_history_collection.find({
                "baseAsset": symbol,
                "timestamp": {"$gte": start_time, "$lte": end_time}
            }, {"_id": 0, "timestamp": 1, "close": 1}).sort("timestamp", 1))

            # Format and store the results
            result[symbol] = [{
                "timestamp": record["timestamp"],
                "price": float(record["close"])
            } for record in data]

        return jsonify({
            "status": "success",
            "data": result
        }), 200

    except ValueError as ve:
        return jsonify({
            "status": "error",
            "message": str(ve)
        }), 400
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)  # Run Flask app on all available network interfaces
