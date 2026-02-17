import os
import time
from datetime import datetime, timedelta, timezone
import requests
from pymongo import MongoClient
import pandas as pd  # Optional for easier date handling
from dotenv import load_dotenv

# Binance API endpoints
API_URL_KLINES = "https://api.binance.com/api/v3/klines"
INTERVAL = "15m"
LIMIT = 1000

# Load environment variables for MongoDB credentials
load_dotenv()
MONGO_USERNAME = os.getenv("MONGO_USERNAME")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD")
MONGO_URI = f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}@localhost:27017/"
DATABASE = "crypto_history"
RAW_HISTORY_COLLECTION = "raw_history"
CRYPTO_LIST_COLLECTION = "crypto_list"

# Connect to MongoDB
client = MongoClient(MONGO_URI)
db = client[DATABASE]
raw_history_collection = db[RAW_HISTORY_COLLECTION]
crypto_list_collection = db[CRYPTO_LIST_COLLECTION]

def fetch_klines(symbol, interval, start_time, limit=1000):
    # Make sure start_time is in UTC before converting to timestamp
    if start_time.tzinfo is None:
        start_time = start_time.replace(tzinfo=timezone.utc)


    params = {
        "symbol": symbol,
        "interval": interval,
        "startTime": int(start_time.timestamp() * 1000),
        "limit": limit
    }
    response = requests.get(API_URL_KLINES, params=params)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to fetch data for {symbol}: {response.status_code}")
        return None

def check_and_fill_gaps(symbol):
    """
    Checks the database for missing 15-minute intervals over the past 3 months
    and fills them by fetching from Binance API.
    """
    # Define the time range for the past 3 months
    end_time = datetime.utcnow().replace(tzinfo=timezone.utc)
    start_time = (end_time - timedelta(days=90)).replace(tzinfo=timezone.utc)

    # Retrieve existing data within the past 3 months for the symbol
    existing_data = list(raw_history_collection.find({
        "baseAsset": symbol,
        "timestamp": {"$gte": int(start_time.timestamp() * 1000), "$lte": int(end_time.timestamp() * 1000)}
    }).sort("timestamp", 1))

    # Convert MongoDB timestamps to a list of datetime objects
    timestamps = [datetime.fromtimestamp(entry['timestamp'] / 1000, tz=timezone.utc) for entry in existing_data]

    # Identify gaps greater than 15 minutes between consecutive timestamps
    missing_times = []
    for i in range(1, len(timestamps)):
        diff = timestamps[i] - timestamps[i - 1]
        if diff > timedelta(minutes=15):
            gap_start = timestamps[i - 1] + timedelta(minutes=15)
            while gap_start < timestamps[i]:
                missing_times.append(gap_start)
                gap_start += timedelta(minutes=15)

    # Report and fetch data for each missing interval if there are gaps
    if not missing_times:
        print(f"No missing data for {symbol}")
    else:
        print(f"Found {len(missing_times)} missing intervals for {symbol}")

        # Group contiguous missing timestamps into ranges for efficient fetching
        gaps = []
        gap_start = missing_times[0]
        for i in range(1, len(missing_times)):
            if (missing_times[i] - missing_times[i - 1]) > timedelta(minutes=15):
                gaps.append((gap_start, missing_times[i - 1]))
                gap_start = missing_times[i]
        gaps.append((gap_start, missing_times[-1]))

        # Fetch and insert data for each gap
        for gap_start, gap_end in gaps:
            current_start = gap_start
            print(f"Filling gap from {gap_start} to {gap_end}")
            last_record_time = (gap_start - timedelta(minutes=15)).replace(tzinfo=timezone.utc)  # Initialize as a datetime

            i = 0
            while current_start < gap_end:
                data = fetch_klines(symbol + "USDT", INTERVAL, current_start, limit=1000)
                i+=1

                if data:
                    records = []
                    for entry in data:
                        record_time = datetime.utcfromtimestamp(entry[0] / 1000).replace(tzinfo=timezone.utc)

                        # Check if this timestamp is within the gap range
                        if gap_start <= record_time <= gap_end and last_record_time < record_time:
                            record = {
                                "timestamp": int(record_time.timestamp() * 1000),  # Convert back to timestamp
                                "close": float(entry[4]),
                                "baseAsset": symbol,
                                "quoteAsset": "USDT"
                            }
                            records.append(record)

                    if records:
                        raw_history_collection.insert_many(records)
                        print(f"Inserted {len(records)} records for {symbol} from {records[0]['timestamp']} to {records[-1]['timestamp']}")

                    # Update current_start to the last timestamp from the API data
                    last_record_time = datetime.utcfromtimestamp(data[-1][0] / 1000).replace(tzinfo=timezone.utc)  # Update correctly
                    current_start = last_record_time + timedelta(minutes=15)

                else:
                    print(f"Failed to retrieve data for {symbol} between {current_start} and {gap_end}")
                    break
                time.sleep(3)  # Respect Binance API rate limits

def run_periodic_check():
    """
    Runs the gap checking and filling for each symbol every 30 minutes.
    """
    # Get a list of symbols from the crypto_list collection
    symbols = crypto_list_collection.distinct("symbol")
    for symbol in symbols:
        print("Running gap check for {}...".format(symbol))
        check_and_fill_gaps(symbol)
        print("Gap check completed for {}.".format(symbol))
        print("----------")

if __name__ == "__main__":
    # Run the check every 30 minutes
    while True:
        print("Running gap check...")
        run_periodic_check()
        print("Gap check completed. Sleeping for 30 minutes...")
        time.sleep(1800)  # Wait for 30 minutes
