from etl.extract import search_artist, fetch_artist_top_tracks, fetch_similar_artists
from etl.transform import transform_tracks
from etl.load import load_to_sqlite


def run_pipeline(user_artist):

    artist = search_artist(user_artist)

    if not artist:
        return None

    all_tracks = []

    seed_tracks = fetch_artist_top_tracks(artist)
    all_tracks.append(seed_tracks)

    similar = fetch_similar_artists(artist)

    for sim in similar:
        tracks = fetch_artist_top_tracks(sim)
        all_tracks.append(tracks)

    df = transform_tracks(all_tracks)

    load_to_sqlite(df)

    return artist