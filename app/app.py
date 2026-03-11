import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px

from main_etl import run_pipeline

st.title("Music Recommendation Explorer")

artist_input = st.text_input("Enter your favorite artist")

# session state flag
if "data_loaded" not in st.session_state:
    st.session_state.data_loaded = False


if st.button("Fetch Music Data"):

    with st.spinner("Running ETL pipeline..."):

        artist = run_pipeline(artist_input)

    if not artist:
        st.error("Artist not found")
    else:
        st.success(f"Using artist: {artist}")
        st.session_state.data_loaded = True


# Only show charts if user fetched data
if st.session_state.data_loaded:

    conn = sqlite3.connect("data/music.db")

    df = pd.read_sql("SELECT * FROM tracks", conn)

    conn.close()

    st.subheader("Top Tracks")

    top_tracks = df.sort_values("playcount", ascending=False).head(15)

    fig = px.bar(
        top_tracks,
        x="track_name",
        y="playcount",
        color="artist_name"
    )

    st.plotly_chart(fig, width="stretch")

    fig2 = px.scatter(
        df,
        x="listeners",
        y="playcount",
        color="artist_name",
        hover_data=["track_name"]
    )

    st.plotly_chart(fig2, width="stretch")

    st.download_button(
        "Download Cleaned Dataset",
        df.to_csv(index=False),
        file_name="music_data.csv"
    )

else:
    st.info("Enter an artist and click 'Fetch Music Data' to begin.")