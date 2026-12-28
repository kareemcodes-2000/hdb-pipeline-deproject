from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

RUN = "cd /opt/project && /home/airflow/pipeline-venv/bin/python -c" 

def step(name): 
    """ one task in steps --> run that scripts main() in pipeline"""
    return BashOperator(
        task_id = name, 
        bash_command = f'{RUN} "from src import {name}; {name}.main()"',
    )

with DAG(
    dag_id = "hdb_pipeline", 
    schedule = "0 3 * * 1", #every monday at 3 am 
    start_date = datetime(2026, 1, 1), 
    catchup = False, 
    default_args = {"retries": 1, "retry_delay": timedelta(minutes=2)}, 
    tags = ["hdb"], 
) as dag: 
    extract = step("extract")
    transform = step("transform")
    scrape_mrt = step("scrape_mrt")
    geocode = step("geocode")
    load = step("load")

    extract >> transform 
    [transform, scrape_mrt] >> geocode >> load #dependency