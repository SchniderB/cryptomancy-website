"""
This script converts all the cryptocurrency history previously extracted from Binance
in CSV format and converts it to JSON files that are easier to integrate into the
MongoDB database.

Created on Mon Nov 21 10:21:00 2024

@author: Boris
"""

import csv
import json
import os
from datetime import datetime, timezone, timedelta

# Folder paths
CSV_FOLDER = "./price_history_data/"
JSON_FOLDER = "./json_data/"
QUOTE_ASSET = "USDT"

# Ensure the JSON folder exists
if not os.path.exists(JSON_FOLDER):
    os.makedirs(JSON_FOLDER)

def csv_to_json(csv_file, json_file, base_asset, quote_asset):
    """
    Function to convert each CSV file to a JSON file with only the elements of interest
    for the cryptocurrency price history database. This function reduces the history
    granularity to reduce the data size.
    :param csv_file: Name of the input CSV file
    :param json_file: Name of the output JSON file
    :param base_asset: Cryptocurrency of the selected price history
    :param quote_asset: Quote asset, which should always be USDT in this case
    """
    with open(csv_file, mode='r') as file:
        csv_reader = csv.DictReader(file)
        data = []

        one_year_ago = datetime.now(timezone.utc) - timedelta(days=365)
        last_day_entry = None
        last_10min_entry = None

        for row in csv_reader:
            # Convert UTC date string to a datetime object
            row_time = datetime.strptime(row["Timestamp"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
            # Convert UTC date string to Unix timestamp in milliseconds
            timestamp = int(datetime.strptime(row["Timestamp"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp() * 1000)

            # Determine if the row is older than 1 year
            if row_time < one_year_ago:
                # Retain one data point per day (keep the last entry of the day)
                if not last_day_entry or row_time.date() > last_day_entry.date():
                    entry = {
                        "timestamp": timestamp,
                        "close": row["Close"],
                        "baseAsset": base_asset,
                        "quoteAsset": quote_asset
                    }
                    data.append(entry)
                    last_day_entry = row_time
            else:
                # Retain data every 10 minutes (threshold: 8 minutes)
                if not last_10min_entry or (row_time - last_10min_entry).total_seconds() >= 8 * 60:
                    entry = {
                        "timestamp": timestamp,
                        "close": row["Close"],
                        "baseAsset": base_asset,
                        "quoteAsset": quote_asset
                    }
                    data.append(entry)
                    last_10min_entry = row_time

    # Write the processed data to a JSON file
    with open(json_file, mode='w') as file:
        json.dump(data, file, indent=4)

def convert_all_csv_to_json():
    """
    Main function of the script that converts all the history price CSV files to JSON
    files
    """
    for csv_filename in os.listdir(CSV_FOLDER):
        if csv_filename.endswith(".csv"):
            # Extract the base asset from the filename (e.g., "ADA" from "ADA_price_history_binance.csv")
            if csv_filename.split('_')[0][-4:] == "USDT":
                base_asset = csv_filename.split('_')[0][:-len(QUOTE_ASSET)]  # Necessary to avoid empty input and cannot use rstrip(QUOTE_ASSET) because some base assets that include USD in their name are cut as well
                csv_file = os.path.join(CSV_FOLDER, csv_filename)
                json_file = os.path.join(JSON_FOLDER, f"{base_asset}_price_history.json")

                print(f"Converting {csv_file} to {json_file} with baseAsset {base_asset} and quoteAsset USDT...")
                csv_to_json(csv_file, json_file, base_asset, QUOTE_ASSET)
                print(f"{json_file} created successfully.")
            else:
                print("/!\\ The file {} has been ignored because the concerned pair does not end with USDT /!\\".format(csv_filename))


# Run the conversion
if __name__ == "__main__":
    convert_all_csv_to_json()
