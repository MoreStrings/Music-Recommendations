import os
import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

DB_PATH = os.path.abspath(os.path.join("data", "music.db"))

st.title("🎵 Music ETL Dashboard")

# --- Load data ---
conn = sqlite3.connect(DB_PATH)
df = pd.read_sql("SELECT * FROM tracks", conn)
conn.close()

st.sidebar.header("Filter")
artist_filter = st.sidebar.text_input("Artist Name Contains")
if artist_filter:
    df = df[df["artist_name"].str.contains(artist_filter, case=False)]

# --- EDA Charts ---
st.subheader("Top Tracks by Playcount")
top_tracks = df.sort_values("playcount", ascending=False).head(20)
fig = px.bar(top_tracks, x="track_name", y="playcount", color="artist_name")
st.plotly_chart(fig, width="stretch")

st.subheader("Scatter: Playcount vs Listeners")
fig2 = px.scatter(df, x="listeners", y="playcount", color="artist_name", hover_data=["track_name"])
st.plotly_chart(fig2, width="stretch")

# --- Downloadable Data ---
st.subheader("Download Data")
csv = df.to_csv(index=False)
st.download_button("Download CSV", csv, "music_data.csv", "text/csv")