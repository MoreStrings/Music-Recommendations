import requests
import os
from dotenv import load_dotenv
from utils.logging_utils import log_info, log_error

load_dotenv()

API_KEY = os.getenv("LASTFM_API_KEY")
BASE_URL = "http://ws.audioscrobbler.com/2.0/"


def search_artist(artist_name):
    params = {
        "method": "artist.search",
        "artist": artist_name,
        "api_key": API_KEY,
        "format": "json",
        "limit": 1
    }

    r = requests.get(BASE_URL, params=params)

    if r.status_code != 200:
        return None

    data = r.json()

    results = data.get("results", {}).get("artistmatches", {}).get("artist", [])

    if not results:
        return None

    return results[0]["name"]


def fetch_artist_top_tracks(artist):

    params = {
        "method": "artist.gettoptracks",
        "artist": artist,
        "api_key": API_KEY,
        "format": "json",
        "limit": 50
    }

    r = requests.get(BASE_URL, params=params)

    if r.status_code != 200:
        log_error(f"Failed fetching tracks for {artist}")
        return []

    data = r.json()
    tracks = data.get("toptracks", {}).get("track", [])

    processed_tracks = []
    for t in tracks:
        processed_tracks.append({
            "track_name": t["name"],
            "artist_name": t["artist"]["name"],
            "playcount": int(t["playcount"]),
            "listeners": int(t["listeners"]),
            "rank": int(t.get("@attr", {}).get("rank", 0)),
            "duration": int(t.get("duration", 0)) if t.get("duration") else None,
            "tags": [tag["name"] for tag in t.get("toptags", {}).get("tag", [])] if t.get("toptags") else []
        })
    return processed_tracks


def fetch_similar_artists(artist, limit=5):

    params = {
        "method": "artist.getsimilar",
        "artist": artist,
        "api_key": API_KEY,
        "format": "json",
        "limit": limit
    }

    r = requests.get(BASE_URL, params=params)

    if r.status_code != 200:
        return []

    data = r.json()

    artists = data.get("similarartists", {}).get("artist", [])

    return [a["name"] for a in artists]