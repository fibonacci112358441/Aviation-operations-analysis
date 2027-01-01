from prefect import flow, task

from fetch_aircraft import (
    fetch_aircraft,
    transform_data,
    load_data
)

from src.validate_live_data import validate_live_data


# Task 1: Extract
@task(retries=2, retry_delay_seconds=15, persist_result=False)
def extract():
    return fetch_aircraft()


# Task 2: Transform
@task(persist_result=False)
def transform(data):
    return transform_data(data)


# Task 3: Load
@task(retries=2, retry_delay_seconds=10, persist_result=False)
def load(rows):
    load_data(rows)


# Task 4: Validate
@task(persist_result=False)
def validate():
    return validate_live_data()


# Data pipeline
@flow(name="Live Aviation ETL", log_prints=True)
def live_aircraft_flow():

    raw_data = extract()

    clean_data = transform(raw_data)

    load(clean_data)

    validate()


# Automated scheduling
if __name__ == "__main__":
    live_aircraft_flow.serve(
        name="aviation-every-5-minutes",
        interval=300
    )