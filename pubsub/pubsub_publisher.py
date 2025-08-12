import json
import time
import random
import logging
import sys
from datetime import datetime
from google.cloud import pubsub_v1

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("pubsub_publisher_log.log"),  
        logging.StreamHandler(sys.stdout)                
    ]
)
logger = logging.getLogger(__name__)

PROJECT_ID = "bde-i-462116"
TOPIC_ID = "status-stream"

publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)

CAR_ID = "UB101"

def get_fake_status():
    return random.choice(["idle", "moving"])

def get_fake_location():
    return {
        "lat": round(28.60 + random.random() / 100, 6),
        "lng": round(77.20 + random.random() / 100, 6)
    }

while True:
    data = {
        "car_id": CAR_ID,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "status": get_fake_status(),
        "location": get_fake_location()
    }
    message = json.dumps(data).encode("utf-8")
    publisher.publish(topic_path, message)
    logger.info(f"Published: {data}")
    time.sleep(3)

logger.info("Publishing data...")
