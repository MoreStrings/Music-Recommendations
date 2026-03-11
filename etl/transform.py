import pandas as pd

def transform_tracks(raw_tracks_list):
    all_tracks = []
    for tracks in raw_tracks_list:
        for track in tracks:
            all_tracks.append({
                "track_name": track["name"],
                "artist_name": track["artist"]["name"],
                "playcount": int(track["playcount"]),
                "listeners": int(track["listeners"])
            })
    df = pd.DataFrame(all_tracks)
    return df