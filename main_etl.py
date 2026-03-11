from etl.extract import search_artist, fetch_artist_top_tracks, fetch_similar_artists
from etl.transform import transform_tracks
from etl.load import load_to_sqlite
from utils.logging_utils import log_info, log_error

def run_pipeline(user_artist):

    log_info(f"Pipeline started for input: '{user_artist}'")

    artist = search_artist(user_artist)

    if not artist:
        log_error(f"Artist not found for input: '{user_artist}'")
        return None

    log_info(f"Resolved artist: {artist}")
    all_tracks = []

    seed_tracks = fetch_artist_top_tracks(artist)
    log_info(f"Fetched {len(seed_tracks)} tracks for seed artist: {artist}")
    all_tracks.append(seed_tracks)

    similar = fetch_similar_artists(artist)
    log_info(f"Found {len(similar)} similar artists: {similar}")

    for sim in similar:
        tracks = fetch_artist_top_tracks(sim)
        log_info(f"Fetched {len(tracks)} tracks for similar artist: {sim}")
        all_tracks.append(tracks)

    df = transform_tracks(all_tracks)
    log_info(f"Transformed {len(df)} total track rows")

    load_to_sqlite(df)
    log_info("Data loaded to SQLite successfully")

    return artist