import os
from dotenv import load_dotenv
import requests
import time
from utils.logging_utils import log_info

load_dotenv()

API_KEY = os.getenv("LASTFM_API_KEY")
BASE_URL = "http://ws.audioscrobbler.com/2.0/"

def fetch_artist_top_tracks(artist):
    params = {
        "method": "artist.gettoptracks",
        "artist": artist,
        "api_key": API_KEY,
        "format": "json",
        "limit": 50
    }
    response = requests.get(BASE_URL, params=params)
    if response.status_code == 200:
        log_info(f"Fetched top tracks for {artist}")
        return response.json()["toptracks"]["track"]
    else:
        log_info(f"Failed to fetch {artist}: {response.status_code}")
        return []

# Lazy generator for multiple artists
def fetch_artists_lazy(artist_list, chunk_size=2, delay=1):
    for i in range(0, len(artist_list), chunk_size):
        chunk = artist_list[i:i+chunk_size]
        for artist in chunk:
            yield fetch_artist_top_tracks(artist)
        time.sleep(delay)  # avoid API rate limits