"""
This script extract all the cryptocurrency history from Binance via Binance's API
with a time interval of 5 minutes between the data points and for any cryptocurrency
pair that includes the USDT as a quote asset.

Created on Mon Nov 21 10:21:00 2024

@author: Boris
"""

import os
import requests
import time
import csv
from datetime import datetime

# Binance API URL for Kline data and exchange info
API_URL_KLINES = "https://api.binance.com/api/v3/klines"
API_URL_EXCHANGE_INFO = "https://api.binance.com/api/v3/exchangeInfo"

# Parameters for the Binance API
INTERVAL = "5m"  # 5-minute interval
LIMIT = 1000  # Binance max limit is 1000 per request

# Folder where CSV files will be saved
DATA_FOLDER = "./price_history_data/"

# Ensure the folder exists
if not os.path.exists(DATA_FOLDER):
    os.makedirs(DATA_FOLDER)

def fetch_klines(symbol, interval, start_time, limit=1000):
    """
    Function to fecth Kline data from Binance API
    :param symbol: Symbol of the asset pair, e.g. BTCUSDT
    :param interval: Time interval, e.g. 5m
    :param start_time: Timestamp of the first data point of the history to extract
    :param limit: Max number of data points extracted per request, Binance's limit is 1000 per request
    :return: The response if the API request was successful, else returns None
    """
    params = {
        "symbol": symbol,
        "interval": interval,
        "startTime": start_time,
        "limit": limit
    }
    response = requests.get(API_URL_KLINES, params=params)

    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to fetch data for {symbol}: {response.status_code}")
        return None

def write_to_csv(data, symbol):
    """
    Function to write the Kline data extracted from Binance to a CSV file
    :param data: Data returned as a response from Binance's Kline API request
    :param symbol: Symbol of the asset pair, e.g. BTCUSDT
    """
    filename = os.path.join(DATA_FOLDER, f"{symbol}_price_history_binance.csv")
    with open(filename, "a", newline="") as file:
        writer = csv.writer(file)
        for entry in data:
            writer.writerow([
                datetime.utcfromtimestamp(entry[0] / 1000),  # Convert ms to datetime
                entry[1],  # Open price
                entry[2],  # High price
                entry[3],  # Low price
                entry[4],  # Close price
                entry[5],  # Volume
                entry[6]   # Close time (optional)
            ])

def fetch_all_symbols():
    """
    Function to extract all the available symbols on Binance from Binance exchangeInfo
    API endpoint
    :return: The list of all the symbol pairs available on Binance that have the USDT as
    quote asset in the pair
    """
    response = requests.get(API_URL_EXCHANGE_INFO)

    if response.status_code == 200:
        data = response.json()
        symbols = [symbol['symbol'] for symbol in data['symbols'] if symbol['quoteAsset'] == 'USDT']
        return symbols
    else:
        print(f"Failed to fetch symbols: {response.status_code}")
        return None

def get_completed_symbols():
    """
    Function to check which symbol history data have already been downloaded based
    on the symbol found in the filenames
    """
    completed_files = [f.split('_price_history_binance.csv')[0] for f in os.listdir(DATA_FOLDER) if f.endswith('_price_history_binance.csv')]
    return completed_files

def extract_all_price_history():
    """
    Main function to loop and fetch the price history for all symbols
    """
    symbols = fetch_all_symbols()

    if not symbols:
        print("No symbols available.")
        return

    # Get the list of symbols that already have CSV files
    completed_symbols = get_completed_symbols()

    # Find the index of the last completed symbol in the symbols list
    start_index = 0
    for i, symbol in enumerate(symbols):
        if symbol not in completed_symbols:
            break
        else:
            start_index = i
    print(f"Found {len(symbols)} symbols to fetch data for. Starting from index {start_index}.")

    # Loop through each symbol and extract historical data
    for symbol in symbols[start_index:]:
        print(f"Fetching data for {symbol}...")
        start_time = 0  # Fetch from the earliest available time
        count = 0

        # Write the header for the CSV file
        filename = os.path.join(DATA_FOLDER, f"{symbol}_price_history_binance.csv")
        with open(filename, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["Timestamp", "Open", "High", "Low", "Close", "Volume", "Close Time"])

        # Loop through historical data
        while True:
            data = fetch_klines(symbol, INTERVAL, start_time)

            if data:
                write_to_csv(data, symbol)
                start_time = data[-1][0] + 1  # Update start time to fetch the next batch of data
                count += len(data)
                print(f"Fetched {len(data)} records for {symbol}, total: {count}")

                # Sleep for 1 second to respect Binance's rate limits
                time.sleep(3)
            else:
                print(f"No more data available for {symbol} or an error occurred.")
                time.sleep(60)  # Wait one minute when a cryptocurrency has been fully downloaded to give more time to the API
                break


# Run the script
if __name__ == "__main__":
    extract_all_price_history()
