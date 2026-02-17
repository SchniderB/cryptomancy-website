# Deploy MongoDB database

## Data download
The process took several days and required to frequently restart the download:
```bash
python3 utils/extract_binance_history.py
```

## Data format conversion
The CSV files are converted to JSON files:
```bash
python3 utils/convert_history_2json.py
```
Once all the JSON files have been generated, make sure to save the CSV files on an
external hard desk and to remove them from the computer to save space.

## Database Docker deployment
```bash
docker compose up -d
```
Make sure that the MongoDB credentials are stored in the file `.env` which is automatically loaded by Docker:
- MONGO_USERNAME: User name used for MongoDB and the API
- MONGO_PASSWORD: Password used for MongoDB and the API
- MONGO_DATA_PATH: Default local volume storage page for MongoDB (e.g. ./dbAppTest/data/db)

## Create and populate the database
```bash
docker cp json_data mongodb:/json_data
docker exec -it mongodb bash
for file in /json_data/*.json; do
    mongoimport \
      --db crypto_history \
      --collection raw_history \
      --file "$file" \
      --jsonArray \
      -u <MONGO_USERNAME> \
      -p <MONGO_PASSWORD> \
      --authenticationDatabase admin
done
```

## Index the important fields to avoid redundancy in the data points
### Connect to the database
```bash
docker exec -it mongodb bash
mongosh -u <MONGO_USERNAME> -p <MONGO_PASSWORD> --authenticationDatabase admin
```

### Index the timestamp and baseAsset
```nosql
use crypto_history;
db.raw_history.createIndex(
    { timestamp: 1, baseAsset: 1 },
    { unique: true }
);
```

## Verify that the content of the database has been uploaded properly
### Connect to the database
```bash
docker exec -it mongodb bash
mongosh -u <MONGO_USERNAME> -p <MONGO_PASSWORD> --authenticationDatabase admin
```

### Perform some commands to verify the content of the database
```nosql
use crypto_history;
db.raw_history.countDocuments();  // Counts all documents in the collection
db.raw_history.find({ baseAsset: "BTC" }).limit(5).pretty();  // Sample query for BTC
```

## Create a collection that contains the unique list of cryptocurrencies available in the database
### Create the collection for the first time
First connect to the database as usual.
```nosql
use crypto_history
db.createCollection("crypto_list")
db.crypto_list.createIndex({ id: 1 }, { unique: true })
db.crypto_list.createIndex({ symbol: 1 }, { unique: true })
```

### Fill and update the collection with the distinct list of cryptocurrency symbols
```bash
python3 utils/update_crypto_list.py
```

## Make a dump to back up the database
```bash
docker exec -it mongodb mongodump -u <MONGO_USERNAME> -p <MONGO_PASSWORD> --authenticationDatabase admin --out /backup
```

## Download the latest prices
```bash
python3 utils/update_current_price.py
```

## Fills the gaps in the history
```bash
python3 utils/fill_mongo_holes.py
```
