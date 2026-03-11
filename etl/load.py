import sqlite3

def load_to_sqlite(df, db_path="data/music.db", table_name="tracks"):
    conn = sqlite3.connect(db_path)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    conn.close()