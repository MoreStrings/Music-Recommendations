# main_etl.py
from etl.extract import fetch_artists_lazy
from etl.transform import transform_tracks
from etl.load import load_to_sqlite

artists = ["Adele", "Ed Sheeran", "Coldplay", "The Weeknd"]
raw_tracks = fetch_artists_lazy(artists)
df = transform_tracks(raw_tracks)
load_to_sqlite(df)
print("ETL completed!")