from etl.extract import search_artist, fetch_artist_top_tracks, fetch_similar_artists
from etl.transform import transform_tracks
from etl.load import load_to_sqlite
from utils.logging_utils import log_info, log_error


def run_pipeline(user_artist: str):
    log_info(f"Pipeline started for input: '{user_artist}'")

    artist = search_artist(user_artist)
    if not artist:
        log_error(f"Artist not found for input: '{user_artist}'")
        return None

    log_info(f"Resolved artist: {artist}")

    similar = fetch_similar_artists(artist, limit=10)
    log_info(f"Found {len(similar)} similar artists: {similar}")

    # Build a list of generators — each yields tracks lazily as API calls complete
    all_artist_generators = []

    seed_gen = fetch_artist_top_tracks(artist, limit=20)
    all_artist_generators.append(seed_gen)
    log_info(f"Queued seed artist: {artist}")

    for sim in similar:
        gen = fetch_artist_top_tracks(sim, limit=20)
        all_artist_generators.append(gen)
        log_info(f"Queued similar artist: {sim}")

    # transform consumes generators one track at a time
    raw_df, clean_df = transform_tracks(all_artist_generators)

    log_info(f"Raw rows: {len(raw_df)} | Clean rows: {len(clean_df)}")

    load_to_sqlite(raw_df, clean_df)
    log_info("Data loaded to SQLite (tracks_raw + tracks_clean)")

    return artist