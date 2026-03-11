# Music Recommendation System (ETL Pipeline Project)

This project implements a **modular ETL (Extract–Transform–Load) pipeline** that collects music data using the **Last.fm API**, processes it, and displays interactive analytics through a **web dashboard**.

---

# Project Overview

The system allows users to enter an artist name.
The pipeline then:

1. Fetches the artist from the **Last.fm API**
2. Retrieves similar artists
3. Collects top tracks for each artist
4. Cleans and transforms the data
5. Stores results in a SQLite database
6. Displays interactive analytics through a **Streamlit dashboard**

The processed dataset can also be **downloaded by the user**.

---

# ETL Pipeline

## Extract

Data is collected from the **Last.fm API** using HTTP requests.

Data collected includes:

* artist name
* track name
* playcount
* listener count
* track duration
* genre tags

To reduce API usage, responses are cached locally.

---

## Transform

The raw API data is cleaned and enriched with additional analytical features.

Examples of transformations:

| Feature            | Description                                        |
| ------------------ | -------------------------------------------------- |
| plays_per_listener | playcount divided by listeners (replay engagement) |
| duration_bucket    | track duration grouped into ranges                 |
| playcount_tier     | categorization of track popularity                 |
| num_tags           | number of genre tags                               |
| top_tag            | primary genre tag                                  |

These transformations allow more meaningful analysis of the music dataset.

---

## Load

Processed data is stored in a **SQLite database**.

Tables include:

```text
tracks_raw
tracks_clean
```

This allows the data to be reused without re-fetching the API.

---

# Exploratory Data Analysis (EDA)

The web interface provides interactive visualizations using **Plotly** inside **Streamlit**.

Example analyses include:

* track popularity distribution
* listeners vs playcount comparison
* replay engagement analysis
* genre tag frequency
* track duration distribution
* artist comparison

Users can interact with the charts to explore the dataset.

---

# Web Interface

The dashboard allows users to:

* search for an artist
* run the ETL pipeline
* view interactive charts
* inspect raw and processed datasets
* download data as CSV

The dashboard is implemented using **Streamlit**.

---

# Project Structure

```text
project/
│
├── app/                # Streamlit dashboard
├── etl/
│   ├── extract.py      # API extraction
│   ├── transform.py    # cleaning and feature engineering
│   └── load.py         # SQLite storage
│
├── data/
│   ├── music.db        # SQLite database (not tracked by git)
│   └── cache/          # cached API responses (not tracked by git)
│
├── utils/              # helper utilities
│
├── main_etl.py         # pipeline orchestration
├── run.py              # launch dashboard
├── requirements.txt
├── .envformat.txt
└── README.md
```

---

# Technologies Used

* Python
* **Pandas**
* **Streamlit**
* **Plotly**
* **SQLite**
* **SQLAlchemy**
* **Last.fm API

---

# Installation

## 1. Install dependencies

```bash
pip install -r requirements.txt
```

Recommended to make a virtual environment. Virtual environments named venv get ignored for git as per the gitignore.

---

## 2. Create environment variables

Create a `.env` file based on `.envformat.txt`.

Example:

```
LASTFM_API_KEY=YOUR_API_KEY
```

You can obtain an API key from the **Last.fm developer portal**. For the **Callback URL** make sure its | http://localhost:8000/callback |

---

# Running the Application

Run the dashboard:

```bash
python run.py
```

Streamlit will start a local web server where the dashboard can be accessed.

---

# Logging

The pipeline includes logging to track:

* API requests
* caching behavior
* ETL pipeline progress
* error handling

Logs are stored in:

```
etl.log
```

---

# Additional Implementation Details

The project also incorporates:

* **Caching** of API responses
* **Modular architecture**
* **Interactive EDA dashboard**
* **Downloadable datasets**
* **Logging for pipeline monitoring**

---
**Notes**

When you don't need to fetch new data, test the dashboard using the same artist to make use of the cache and avoid getting rate limited.