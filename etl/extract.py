import requests
import os
import json
import time
import hashlib
from datetime import datetime, timedelta
from dotenv import load_dotenv
from utils.logging_utils import log_info, log_error

load_dotenv()

API_KEY = os.getenv("LASTFM_API_KEY")
BASE_URL = "http://ws.audioscrobbler.com/2.0/"
CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "cache")
CACHE_TTL_HOURS = 24


# Caching helpers

def _cache_path(key: str) -> str:
    os.makedirs(CACHE_DIR, exist_ok=True)
    hashed = hashlib.md5(key.encode()).hexdigest()
    return os.path.join(CACHE_DIR, f"{hashed}.json")


def _read_cache(key: str):
    path = _cache_path(key)
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        entry = json.load(f)
    expires = datetime.fromisoformat(entry["expires"])
    if datetime.utcnow() > expires:
        os.remove(path)
        log_info(f"Cache expired for key: {key}")
        return None
    log_info(f"Cache hit: {key}")
    return entry["data"]


def _write_cache(key: str, data):
    path = _cache_path(key)
    entry = {
        "expires": (datetime.utcnow() + timedelta(hours=CACHE_TTL_HOURS)).isoformat(),
        "data": data,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(entry, f)


def _get(params: dict):
    """Single API call with rate limiting."""
    time.sleep(0.2)  # stay under 5 req/sec
    r = requests.get(BASE_URL, params=params)
    if r.status_code == 429:
        log_error("Rate limited — sleeping 10s")
        time.sleep(10)
        r = requests.get(BASE_URL, params=params)
    return r

# Public functions

def search_artist(artist_name):

    cache_key = f"search:{artist_name.lower()}"
    cached = _read_cache(cache_key)
    if cached:
        return cached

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

    results = r.json().get("results", {}).get("artistmatches", {}).get("artist", [])
    if not results:
        return None

    name = results[0]["name"]
    _write_cache(cache_key, name)
    return name

def fetch_track_info(track_name: str, artist_name: str) -> dict:
    cache_key = f"trackinfo:{artist_name.lower()}:{track_name.lower()}"
    cached = _read_cache(cache_key)
    if cached:
        return cached

    params = {
        "method": "track.getInfo",
        "track": track_name,
        "artist": artist_name,
        "api_key": API_KEY,
        "format": "json",
    }
    r = _get(params)
    if r.status_code != 200:
        log_error(f"track.getInfo failed for '{track_name}' by {artist_name}")
        return {}

    data = r.json().get("track", {})
    _write_cache(cache_key, data)
    return data

def fetch_artist_top_tracks(artist: str, limit: int = 20):
    """
    Fetch top tracks then enrich each with track.getInfo.
    Yields processed track dicts one at a time (lazy / chunked).
    """
    cache_key = f"toptracks:{artist.lower()}:{limit}"
    cached = _read_cache(cache_key)
    if cached:
        log_info(f"Cache hit — top tracks for {artist}")
        yield from cached
        return

    params = {
        "method": "artist.gettoptracks",
        "artist": artist,
        "api_key": API_KEY,
        "format": "json",
        "limit": limit,
    }
    r = _get(params)
    if r.status_code != 200:
        log_error(f"artist.gettoptracks failed for {artist}: HTTP {r.status_code}")
        return

    top_tracks = r.json().get("toptracks", {}).get("track", [])
    results = []

    for t in top_tracks:
        track_name = t["name"]
        rank = int(t.get("@attr", {}).get("rank", 0))

        info = fetch_track_info(track_name, artist)

        duration_ms = int(info.get("duration", 0) or 0)
        duration_sec = duration_ms // 1000

        tags = [tag["name"] for tag in info.get("toptags", {}).get("tag", [])]

        # track.getInfo has more accurate counts; fall back to top-tracks values
        playcount = int(info.get("playcount") or t.get("playcount") or 0)
        listeners = int(info.get("listeners") or t.get("listeners") or 0)

        track = {
            "track_name": track_name,
            "artist_name": artist,
            "playcount": playcount,
            "listeners": listeners,
            "rank": rank,
            "duration_sec": duration_sec,
            "tags": tags,
        }
        results.append(track)
        yield track

    _write_cache(cache_key, results)
    log_info(f"Fetched and cached {len(results)} tracks for {artist}")



def fetch_similar_artists(artist: str, limit: int = 10):
    cache_key = f"similar:{artist.lower()}:{limit}"
    cached = _read_cache(cache_key)
    if cached:
        return cached

    params = {
        "method": "artist.getsimilar",
        "artist": artist,
        "api_key": API_KEY,
        "format": "json",
        "limit": limit,
    }
    r = _get(params)
    if r.status_code != 200:
        log_error(f"artist.getsimilar failed for {artist}: HTTP {r.status_code}")
        return []

    artists = r.json().get("similarartists", {}).get("artist", [])
    names = [a["name"] for a in artists]
    _write_cache(cache_key, names)
    return names