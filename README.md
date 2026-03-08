🎵 Spotify Playlist Data Pipeline (Airflow + Docker)
📌 Project Overview

This project is an automated data pipeline built using Apache Airflow and Docker.

Instead of manually analyzing playlist data, this pipeline:

Fetches playlist data from a public JSON file

Cleans and transforms the data using Pandas

Saves the processed data locally

Generates a simple summary report

The entire workflow is automated using Airflow and runs inside Docker containers.

This project demonstrates practical concepts of:

Data ingestion

Data transformation

Workflow orchestration

Docker containerization

📂 Dataset Source

The data is fetched from the following public JSON file:

https://raw.githubusercontent.com/rushi4git/spotify-playlist-data/refs/heads/main/spotify_playlist.json

The dataset contains:

track_name

artist_name

album_name

popularity

duration_ms

release_date

🛠️ Technologies Used

Python

Pandas

Requests

Apache Airflow

Docker

PostgreSQL

This project uses a custom Docker image built on top of the official Apache Airflow image.
Additional Python libraries (pandas and requests) are installed inside the image.

🏗️ Project Structure

spotify_playlist_project/
│
├── airflow-docker/
│   ├── dags/
│   │   └── spotify_playlist_pipeline.py
│   ├── data/
│   │   ├── playlist_raw.csv
│   │   ├── playlist_transformed.csv
│   │   └── summary_report.txt
│   ├── logs/
│   ├── plugins/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── requirements.txt
│
└── README.md

🔄 Pipeline Workflow

The Airflow DAG (spotify_playlist_pipeline) contains three tasks:

1️⃣ Fetch Playlist Data

Sends an HTTP request using requests

Converts JSON to a Pandas DataFrame

Saves raw data as:

playlist_raw.csv

2️⃣ Transform Playlist Data

The following transformations are applied:

Convert duration_ms → duration_minutes

Extract release_year from release_date

Remove duplicate tracks

Handle missing values

Create new column: popularity_category

Popularity classification:

0–40 → Low

41–70 → Medium

71–100 → High

The cleaned data is saved as:

playlist_transformed.csv

3️⃣ Generate Summary Report

The pipeline generates a simple report including:

Top 5 most popular tracks

Average track duration

Most frequent artist

Saved as:

summary_report.txt

🐳 How to Run the Project
Step 1: Go to the airflow-docker folder
cd airflow-docker
Step 2: Build the custom Docker image
docker compose build
Step 3: Start the containers
docker compose up -d
Step 4: Open Airflow UI

Go to:

http://localhost:8080

Login credentials:

Username: airflow

Password: airflow

If login does not work, create the user manually:

docker exec -it airflow_webserver airflow users create --username airflow --password airflow --firstname admin --lastname user --role Admin --email admin@example.com

Then restart the webserver:

docker restart airflow_webserver
Step 5: Run the DAG

Turn ON spotify_playlist_pipeline

Click Trigger DAG

Wait until all tasks turn green (success)

)

📊 Output Files

After successful execution, the following files will be generated inside:

airflow-docker/data/

playlist_raw.csv

playlist_transformed.csv

summary_report.txt

⚠️ Challenges Faced

While building this project, I faced a few practical issues and resolved them as follows:

1️⃣ DAG Not Visible in Airflow UI

The DAG was not appearing in the Airflow web interface because Docker was not using the correct dags folder.

Solution:
I navigated to the correct directory and restarted Docker:

cd airflow-docker
docker compose down -v
docker compose up -d

To verify that the DAG file was mounted correctly:

docker exec -it airflow_scheduler ls /opt/airflow/dags
2️⃣ Container Name Conflict Error

I received an error saying the container name was already in use.
This happened because old containers were still running.

Solution:
I removed the old containers manually:

docker rm -f airflow_postgres
docker rm -f airflow_webserver
docker rm -f airflow_scheduler
docker rm -f airflow_init

Then restarted Docker:

docker compose up -d
3️⃣ Airflow Login Error (Invalid Login)

I could not log into the Airflow UI because the user was not created after resetting the database.

Solution:
I manually created the Airflow user:

docker exec -it airflow_webserver airflow users create --username airflow --password airflow --firstname admin --lastname user --role Admin --email admin@example.com

Then restarted the webserver:

docker restart airflow_webserver
4️⃣ Installing Python Packages in Custom Docker Image

While creating a custom Docker image, I initially faced issues installing packages using pip as root.

Solution:
I updated the Dockerfile to use the official Airflow method:

FROM apache/airflow:2.8.1
ENV _PIP_ADDITIONAL_REQUIREMENTS="pandas requests"

Then rebuilt the image:

docker compose build --no-cache
docker compose up -d

In short and simple 👇

Those folders like:

```
2026-03-07
2026-03-08
```

are just **log folders created by Airflow**.

They store the **history of your DAG runs** for each day.

Each folder contains:

* Task logs
* Success or failure messages
* Error details (if any)

So basically:

👉 **They are daily records of what your pipeline did.**
