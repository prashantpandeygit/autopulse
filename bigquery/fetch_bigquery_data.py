from google.cloud import bigquery
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv("PROJECT_ID")
DATASET_ID = os.getenv("DATASET_ID")
TABLE_ID = os.getenv("TABLE_ID")

def fetch_data():
    if not PROJECT_ID or not DATASET_ID or not TABLE_ID:
        raise ValueError("Missing required environment variables for BigQuery configuration.")

    bq_client = bigquery.Client(project=PROJECT_ID)

    query = f"""
        SELECT *
        FROM `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`
        ORDER BY timestamp ASC
        LIMIT 10
    """

    print("Fetching data from BigQuery...")
    df = bq_client.query(query).to_dataframe()

    output_file = os.path.join(os.path.dirname(__file__), "car_status_data.csv")
    df.to_csv(output_file, index=False)
    print(f"Data saved to {output_file}")

    return df

if __name__ == "__main__":
    data = fetch_data()
    print(data)
