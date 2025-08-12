import os
import json
import logging
from dotenv import load_dotenv
from google.cloud import pubsub_v1

load_dotenv()

PROJECT_ID = os.getenv("PROJECT_ID")
SUBSCRIPTION_ID = os.getenv("SUBSCRIPTION_ID")
TIMEOUT = os.getenv("TIMEOUT", None)  

if not PROJECT_ID or not SUBSCRIPTION_ID:
    raise ValueError("Missing PROJECT_ID or SUBSCRIPTION_ID in .env file")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

def callback(message: pubsub_v1.subscriber.message.Message) -> None:
    try:
        decoded = message.data.decode("utf-8")
        logger.info(f"Received: {decoded}")
        message.ack()
    except Exception as e:
        logger.error(f"Failed to process message: {e}")
        message.nack()

def main():
    subscriber = pubsub_v1.SubscriberClient()
    subscription_path = subscriber.subscription_path(PROJECT_ID, SUBSCRIPTION_ID)

    streaming_pull_future = subscriber.subscribe(subscription_path, callback=callback)
    logger.info(f"Listening on {subscription_path}...")

    try:
        streaming_pull_future.result(timeout=None if TIMEOUT is None else float(TIMEOUT))
    except Exception as e:
        logger.error(f"Subscriber error: {e}")
        streaming_pull_future.cancel()

if __name__ == "__main__":
    main()
