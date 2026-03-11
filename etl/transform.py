import pandas as pd

def transform_tracks(raw_tracks_list):
    rows = []

    for tracks in raw_tracks_list:
        for track in tracks:
            # safely convert duration to int
            duration = track.get("duration")
            if duration is None:
                duration = 0
            else:
                duration = int(duration)

            rows.append({
                "track_name": track.get("track_name", ""),
                "artist_name": track.get("artist_name", ""),
                "playcount": int(track.get("playcount", 0)),
                "listeners": int(track.get("listeners", 0)),
                "rank": int(track.get("rank", 0)),
                "duration": duration,
                "num_tags": len(track.get("tags", [])),
                "tags": ", ".join(track.get("tags", []))
            })

    df = pd.DataFrame(rows)

    # Fill missing numeric values just in case
    df["duration"] = df["duration"].fillna(df["duration"].median())
    df["playcount"] = df["playcount"].fillna(0)
    df["listeners"] = df["listeners"].fillna(0)
    df["rank"] = df["rank"].fillna(0)
    df["num_tags"] = df["num_tags"].fillna(0)

    # Remove duplicates
    df = df.drop_duplicates(subset=["track_name", "artist_name"])

    return df