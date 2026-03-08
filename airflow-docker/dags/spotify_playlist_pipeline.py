from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

import requests
import pandas as pd
import os


default_args = {
    "owner": "akshatha",
    "depends_on_past": False,
    "start_date": datetime(2024, 1, 1),
    "retries": 1,
    "retry_delay": timedelta(minutes=5)
}

dag = DAG(
    dag_id="spotify_playlist_pipeline",
    default_args=default_args,
    schedule_interval="@daily",
    catchup=False
)

DATA_PATH = "/opt/airflow/data/"
URL = "https://raw.githubusercontent.com/rushi4git/spotify-playlist-data/refs/heads/main/spotify_playlist.json"


# -------------------------------
# 1 FETCH DATA
# -------------------------------

def fetch_playlist():

    response = requests.get(URL)
    data = response.json()

    df = pd.DataFrame(data["tracks"])

    os.makedirs(DATA_PATH, exist_ok=True)

    df.to_csv(DATA_PATH + "playlist_raw.csv", index=False)

    print("Raw data saved")


# -------------------------------
# 2 TRANSFORM DATA
# -------------------------------

def transform_playlist():

    df = pd.read_csv(DATA_PATH + "playlist_raw.csv")
    df["duration_minutes"] = (df["duration_ms"] / 60000).round(2)
    
    df["release_year"] = pd.to_datetime(df["release_date"]).dt.year

    df = df.drop_duplicates()
    df = df.fillna("Unknown")

    def popularity_category(pop):

        if pop <= 40:
            return "Low"
        elif pop <= 70:
            return "Medium"
        else:
            return "High"

    df["popularity_category"] = df["popularity"].apply(popularity_category)

    df.to_csv(DATA_PATH + "playlist_transformed.csv", index=False)

    print("Transformed data saved")


# -------------------------------
# 3 CREATE SUMMARY REPORT
# -------------------------------

def generate_summary():

    df = pd.read_csv(DATA_PATH + "playlist_transformed.csv")

    top_tracks = df.sort_values("popularity", ascending=False).head(5)
    avg_duration = df["duration_minutes"].mean()
    artist_count = df["artist_name"].value_counts().idxmax()

    report = f"""
Top 5 Popular Tracks
{top_tracks[['track_name','artist_name','popularity']]}

Average Track Duration
{avg_duration}

Most Frequent Artist
{artist_count}
"""

    with open(DATA_PATH + "summary_report.txt", "w") as f:
        f.write(report)

    print("Summary report generated")


# -------------------------------
# TASKS
# -------------------------------

fetch_task = PythonOperator(
    task_id="fetch_playlist_data",
    python_callable=fetch_playlist,
    dag=dag
)

transform_task = PythonOperator(
    task_id="transform_playlist_data",
    python_callable=transform_playlist,
    dag=dag
)

summary_task = PythonOperator(
    task_id="generate_summary_report",
    python_callable=generate_summary,
    dag=dag
)

# DAG ORDER

fetch_task >> transform_task >> summary_task