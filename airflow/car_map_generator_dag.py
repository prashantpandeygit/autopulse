from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2025, 8, 9),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG('car_map_generator', default_args=default_args, schedule_interval='*/5 * * * *') as dag:
    export_csv = BashOperator(
        task_id='export_from_bigquery',
        bash_command='python fetch_bigquery_data.py'
    )

    generate_map = BashOperator(
        task_id='generate_map',
        bash_command='python car_status_path_map.py'
    )

    export_csv >> generate_map
