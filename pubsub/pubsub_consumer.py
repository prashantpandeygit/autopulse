import os
import json
import logging
import sys
from dotenv import load_dotenv
from google.cloud import pubsub_v1, bigquery

load_dotenv()
PROJECT_ID = os.getenv("PROJECT_ID")
SUBSCRIPTION_ID = os.getenv("SUBSCRIPTION_ID")
DATASET_ID = os.getenv("DATASET_ID")
TABLE_ID = os.getenv("TABLE_ID")

if not all([PROJECT_ID, SUBSCRIPTION_ID, DATASET_ID, TABLE_ID]):
    raise ValueError("Missing one or more environment variables in .env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("pubsub_consumer_log.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

subscriber = pubsub_v1.SubscriberClient()
subscription_path = subscriber.subscription_path(PROJECT_ID, SUBSCRIPTION_ID)

bq_client = bigquery.Client(project=PROJECT_ID)
table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

def callback(message):
    try:
        decoded_data = message.data.decode("utf-8")
        logger.info(f"Received message: {decoded_data}")
        data = json.loads(decoded_data)

        row = {
            "car_id": data.get("car_id"),
            "timestamp": data.get("timestamp"),
            "status": data.get("status"),
            "lat": data.get("location", {}).get("lat"),
            "lng": data.get("location", {}).get("lng")
        }

        errors = bq_client.insert_rows_json(table_ref, [row])
        if errors:
            logger.error(f"BigQuery insert errors: {errors}")
            message.nack()
        else:
            logger.info(f"Inserted into BigQuery: {row}")
            message.ack()

    except json.JSONDecodeError:
        logger.error("Invalid JSON format received.")
        message.nack()
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        message.nack()

def main():
    streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)
    logger.info(f"Listening for messages on {subscription_path}...")

    try:
        streaming_pull_future.result()
    except KeyboardInterrupt:
        streaming_pull_future.cancel()
        logger.info("Stopped by user.")

if __name__ == "__main__":
    main()
