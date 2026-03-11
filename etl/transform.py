import pandas as pd


def transform_tracks(raw_tracks_list):

    rows = []

    for tracks in raw_tracks_list:

        for track in tracks:

            rows.append({
                "track_name": track["name"],
                "artist_name": track["artist"]["name"],
                "playcount": int(track["playcount"]),
                "listeners": int(track["listeners"])
            })

    df = pd.DataFrame(rows)

    return df