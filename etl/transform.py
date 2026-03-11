import pandas as pd
from collections import Counter


def transform_tracks(raw_tracks_iter):
    """
    Accepts either:
      - a list of generators  (one per artist, from fetch_artist_top_tracks)
      - a list of lists       (for backwards compatibility)
    Returns (raw_df, clean_df)
    """
    rows = []

    for artist_tracks in raw_tracks_iter:
        for track in artist_tracks:
            rows.append({
                "track_name":    track.get("track_name", ""),
                "artist_name":   track.get("artist_name", ""),
                "playcount":     int(track.get("playcount", 0) or 0),
                "listeners":     int(track.get("listeners", 0) or 0),
                "rank":          int(track.get("rank", 0) or 0),
                "duration_sec":  int(track.get("duration_sec", 0) or 0),
                "tags":          ", ".join(track.get("tags", [])),
                "num_tags":      len(track.get("tags", [])),
                "top_tag":       track["tags"][0] if track.get("tags") else "",
            })

    raw_df = pd.DataFrame(rows)

    if raw_df.empty:
        return raw_df, raw_df.copy()

    # ── Cleaning ──
    clean_df = raw_df.copy()

    # Remove exact duplicates
    clean_df = clean_df.drop_duplicates(subset=["track_name", "artist_name"])

    # Drop tracks with zero playcount (bad data)
    clean_df = clean_df[clean_df["playcount"] > 0]

    # Normalise text
    clean_df["track_name"] = clean_df["track_name"].str.strip()
    clean_df["artist_name"] = clean_df["artist_name"].str.strip()

    # Fill missing numerics
    for col in ["duration_sec", "num_tags"]:
        clean_df[col] = clean_df[col].fillna(0).astype(int)

    # ── Feature engineering ──

    # Plays-per-listener ratio (engagement proxy)
    clean_df["plays_per_listener"] = (
        clean_df["playcount"] / clean_df["listeners"].replace(0, 1)
    ).round(2)

    # Duration buckets
    def duration_bucket(sec):
        if sec <= 0:
            return "unknown"
        elif sec < 120:
            return "< 2 min"
        elif sec < 210:
            return "2–3.5 min"
        elif sec < 300:
            return "3.5–5 min"
        else:
            return "> 5 min"

    clean_df["duration_bucket"] = clean_df["duration_sec"].apply(duration_bucket)

    # Playcount tier
    pc = clean_df["playcount"]
    clean_df["playcount_tier"] = pd.cut(
        pc,
        bins=[0, pc.quantile(0.33), pc.quantile(0.66), pc.max() + 1],
        labels=["low", "mid", "high"],
        include_lowest=True,
    )

    # Reset index
    clean_df = clean_df.reset_index(drop=True)

    return raw_df, clean_df


def get_top_genres(clean_df, top_n=15):
    """Count tag frequency across all tracks."""
    all_tags = []
    for tags_str in clean_df["tags"].dropna():
        if tags_str:
            all_tags.extend([t.strip() for t in tags_str.split(",") if t.strip()])
    counter = Counter(all_tags)
    genre_df = pd.DataFrame(counter.most_common(top_n), columns=["genre", "count"])
    return genre_df