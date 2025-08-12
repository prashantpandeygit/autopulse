import os
import json
from dotenv import load_dotenv
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.datastream.connectors import FlinkKafkaConsumer
from pyflink.common.serialization import SimpleStringSchema
from google.cloud import bigquery

load_dotenv()

PROJECT_ID = os.getenv("PROJECT_ID")
DATASET_ID = os.getenv("DATASET_ID")
TABLE_ID = os.getenv("TABLE_ID")
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "car-status")
KAFKA_GROUP_ID = os.getenv("KAFKA_GROUP_ID", "car-tracker")

if not all([PROJECT_ID, DATASET_ID, TABLE_ID]):
    raise ValueError("Missing BigQuery configuration in .env file.")

bq_client = bigquery.Client(project=PROJECT_ID)
table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

def insert_into_bigquery(record):
    errors = bq_client.insert_rows_json(table_ref, [record])
    if errors:
        print(f"Error inserting: {errors}")

def process_message(msg):
    try:
        record = json.loads(msg)
        if record.get("status") in ["moving", "idle"]:
            insert_into_bigquery(record)
    except Exception as e:
        print(f"Failed to process message: {e}")

env = StreamExecutionEnvironment.get_execution_environment()

consumer = FlinkKafkaConsumer(
    topics=KAFKA_TOPIC,
    deserialization_schema=SimpleStringSchema(),
    properties={
        'bootstrap.servers': KAFKA_BROKER,
        'group.id': KAFKA_GROUP_ID
    }
)

ds = env.add_source(consumer)
ds.map(process_message)

env.execute("CarStatusFlinkJob")
