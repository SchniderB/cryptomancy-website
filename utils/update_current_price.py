"""
This script extracts the current price of all the cryptocurrency pairs available on Binance,
and writes these prices into a local Mongo database.

Created on Tue Oct 29 17:21:00 2024

@author: Boris
"""

import requests
import time
from pymongo import MongoClient
from datetime import datetime, timezone
import os
from dotenv import load_dotenv


# Load environment variables from .env file
load_dotenv()

# Binance API URL for current price
API_URL_PRICES = "https://api.binance.com/api/v3/ticker/price"
MONGO_USERNAME = os.getenv("MONGO_USERNAME")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD")
MONGO_URI = f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}@localhost:27017/"
DATABASE = "crypto_history"
COLLECTION = "raw_history"

def fetch_usdt_pairs(url):
    """
    Function to download the current price of all the cryptocurrency pair symbols available on
    Binance that end with 'USDT'
    :param url: URL of the API endpoint to query to get all the current prices
    :return: A JSON of the current prices obtained from Binance, e.g. [{"symbol":"ETHBTC","price":"0.03671000"},{"symbol":"LTCBTC","price":"0.00101400"}]
    """
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        usdt_pairs = {item['symbol']: item['price'] for item in data if 'USDT' == item['symbol'][-4:]}
        return usdt_pairs
    else:
        print(f"Error fetching data: {response.status_code}")
        return {}

def insert_into_mongodb(mongo_uri, database, collection, prices):
    """
    Function to write the current prices extracted from Binance into a local Mongo
    database.
    :param mongo_uri: URI of the Mongo database
    :param database: Database to be accessed and written
    :param collection: Collection in which the current prices should be written
    :param prices: JSON prices obtained from querying Binance's API
    """
    client = MongoClient(mongo_uri)  # Adjust the URI as needed
    db = client['crypto_history']  # Your database name
    collection = db['raw_history']  # Your collection name
    timestamp = int(datetime.now(timezone.utc).timestamp() * 1000)  # Current timestamp in milliseconds

    for symbol, price in prices.items():
        base_asset = symbol[:-4]  # Necessary to avoid empty input and cannot use rstrip('USDT') because some base assets that include USD in their name are cut as well
        print("Symbol: " + symbol)
        print("Base asset: " + base_asset)
        if base_asset:
            collection.insert_one({'timestamp': timestamp, 'close': price, 'baseAsset': base_asset, 'quoteAsset': 'USDT'})
    print(f"UTC Unix Timestamp: {timestamp}, Current UTC Time: {datetime.utcnow().isoformat()}")

def main():
    """
    Main function that queries Binance's API to extract the current price of all the cryptocurrency pairs
    that include the USDT as a quote asset, and writes these prices into a local Mongo database.
    """
    while True:
        usdt_prices = fetch_usdt_pairs(API_URL_PRICES)
        print("USDT Pairs Prices:")
        for symbol, price in usdt_prices.items():
            print(f"{symbol}: {price}")

        # Insert prices into MongoDB
        insert_into_mongodb(MONGO_URI, DATABASE, COLLECTION, usdt_prices)

        print("\nWaiting for 2 minutes...")
        time.sleep(120)  # Wait for 2 minutes

if __name__ == "__main__":
    main()
