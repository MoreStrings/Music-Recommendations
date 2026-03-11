import sqlite3
import os


def load_to_sqlite(raw_df, clean_df, db_path="data/music.db"):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)

    raw_df.to_sql("tracks_raw", conn, if_exists="replace", index=False)
    clean_df.to_sql("tracks_clean", conn, if_exists="replace", index=False)

    conn.close()