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

    st.subheader("Dataset Preview")
    st.dataframe(df.head(10))

    st.subheader("Descriptive Statistics")
    st.write(df[["playcount","listeners","rank","duration","num_tags"]].describe())

    # Correlation heatmap
    st.subheader("Correlation Heatmap")
    corr = df[["playcount","listeners","rank","duration","num_tags"]].corr()
    fig_corr = px.imshow(corr, text_auto=True, color_continuous_scale="Viridis")
    st.plotly_chart(fig_corr, width="stretch")

    # Skewness and kurtosis
    st.subheader("Skewness & Kurtosis")
    skewness = df[["playcount","listeners","rank","duration","num_tags"]].skew()
    kurtosis = df[["playcount","listeners","rank","duration","num_tags"]].kurtosis()
    st.write("Skewness:")
    st.write(skewness)
    st.write("Kurtosis:")
    st.write(kurtosis)

    # Histogram of numeric columns
    st.subheader("Histograms")
    for col in ["playcount","listeners","rank","duration","num_tags"]:
        fig_hist = px.histogram(df, x=col, nbins=30, title=f"{col} Distribution")
        st.plotly_chart(fig_hist, width="stretch")

    # Box plots
    st.subheader("Box Plots")
    for col in ["playcount","listeners","rank","duration","num_tags"]:
        fig_box = px.box(df, y=col, points="all", title=f"{col} Boxplot")
        st.plotly_chart(fig_box, width="stretch")

    # Pair plot / scatter matrix
    st.subheader("Scatter Matrix (Pair Plot)")
    fig_pair = px.scatter_matrix(
        df,
        dimensions=["playcount","listeners","rank","duration","num_tags"],
        color="artist_name",
        hover_data=["track_name"]
    )
    st.plotly_chart(fig_pair, width="stretch")

    # Top Tracks Bar Chart
    st.subheader("Top Tracks")
    top_tracks = df.sort_values("playcount", ascending=False).head(15)
    fig_top = px.bar(
        top_tracks,
        x="track_name",
        y="playcount",
        color="artist_name"
    )
    st.plotly_chart(fig_top, width="stretch")

    # Scatter of listeners vs playcount
    st.subheader("Listeners vs Playcount")
    fig_scatter = px.scatter(
        df,
        x="listeners",
        y="playcount",
        color="artist_name",
        hover_data=["track_name"]
    )
    st.plotly_chart(fig_scatter, width="stretch")

    # Download cleaned dataset
    st.download_button(
        "Download Cleaned Dataset",
        df.to_csv(index=False),
        file_name="music_data.csv"
    )

else:
    st.info("Enter an artist and click 'Fetch Music Data' to begin.")