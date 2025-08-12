This project demonstrates a real-time data engineering pipeline for ingesting, processing, storing, and visualizing live vehicle telemetry data using Google Cloud Platform (GCP) and modern open-source tools.

We simulate live GPS updates from cars, process them in real-time with Apache Flink, store them in BigQuery, and visualize the paths on an interactive map using folium.



## Tech Stack

**Cloud Platform:** Google Cloud Platform (GCP)

**Messaging:** Pub/Sub

**Stream Processing:** Apache Flink

**Storage:** Big Query

**Visualization:** Folium

**Orchestration:** Apache Airflow

**Version Control:** Git


##  Pipeline Flow

**Publisher**: Sends simulated GPS updates (car_id, status, lat, lng) to Google Pub/Sub.

**Flink Job**: Consumes messages, filters/cleans, and writes to BigQuery.

**BigQuery**: Stores historical location data for querying.

**Visualization**: Fetches recent car data and plots path on a live map.

**Airflow DAGs**: Schedule and automate data ingestion, cleaning, and visualization updates.

## Run Locally

Clone the Repository

```bash
  git clone https://github.com/prashantpandeygit/autopulse.git
  cd autopulse

```

Setup Virtual Environment

```bash
  python3 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt

```

Configure GCP Credentials

```bash
  export GOOGLE_APPLICATION_CREDENTIALS="pubsubkey.json"
```

Run Publisher & Consumer

```bash
  python pubsub/pubsub_publisher.py
  python pubsub/pubsub_consumer.py
```

Run Flink Job

```bash
  python flink/car_status_flink.py
```

View Data in BigQuery

```bash
  SELECT * FROM 'PROJECT_ID.ride_streaming.car_status'
```

Generate Map

```bash
  python bigquery/car_status_map.py
```



## Output

[![Screenshot-2025-08-12-121937.png](https://i.postimg.cc/NMgSHh7b/Screenshot-2025-08-12-121937.png)](https://postimg.cc/XZzQRzPy)

