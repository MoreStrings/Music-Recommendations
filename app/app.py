import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main_etl import run_pipeline
from etl.transform import get_top_genres

# ── Page config ──
st.set_page_config(
    page_title="Music Recommendation Explorer",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="collapsed",
)

PALETTE = ["#FF6B6B","#4ECDC4","#FFE66D","#A8DADC","#F7B2BD","#C9F0DD","#B5838D","#6D6875","#E8C1A0","#84A98C"]

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="'IBM Plex Mono', monospace", color="#E0E0E0", size=12),
    title_font=dict(family="'IBM Plex Mono', monospace", size=14, color="#FFFFFF"),
    colorway=PALETTE,
    margin=dict(l=40, r=20, t=50, b=40),
    xaxis=dict(gridcolor="#222", linecolor="#444"),
    yaxis=dict(gridcolor="#222", linecolor="#444"),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#333"),
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600;700&family=Space+Grotesk:wght@300;400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
    background-color: #0d0d0d;
    color: #e0e0e0;
}
h1, h2, h3 { font-family: 'IBM Plex Mono', monospace !important; }

[data-testid="metric-container"] {
    background: #1a1a1a;
    border: 1px solid #2a2a2a;
    border-radius: 8px;
    padding: 16px !important;
}
[data-testid="metric-container"] label {
    font-family: 'IBM Plex Mono', monospace !important;
    color: #888 !important;
    font-size: 11px !important;
    text-transform: uppercase;
    letter-spacing: 1px;
}
[data-testid="metric-container"] [data-testid="metric-value"] {
    font-family: 'IBM Plex Mono', monospace !important;
    color: #FF6B6B !important;
    font-size: 24px !important;
}
.section-header {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 3px;
    color: #555;
    margin: 32px 0 12px 0;
    padding-bottom: 6px;
    border-bottom: 1px solid #222;
}
[data-testid="stDataFrame"] { border: 1px solid #222; border-radius: 6px; }
[data-baseweb="tab-list"] { background: #111 !important; border-bottom: 1px solid #222; }
[data-baseweb="tab"] { font-family: 'IBM Plex Mono', monospace !important; font-size: 12px !important; color: #666 !important; }
[aria-selected="true"] { color: #FF6B6B !important; }
input[type="text"] { font-family: 'IBM Plex Mono', monospace !important; background: #1a1a1a !important; color: #e0e0e0 !important; }
[data-testid="baseButton-secondary"] {
    background: transparent !important;
    border: 1px solid #FF6B6B !important;
    color: #FF6B6B !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 11px !important;
    letter-spacing: 2px;
    text-transform: uppercase;
}
</style>
""", unsafe_allow_html=True)


def L(fig, **kw):
    fig.update_layout(**{**PLOTLY_LAYOUT, **kw})
    return fig


# ── Header ───
st.markdown("# 🎵 Music Recommendation Explorer")
st.markdown("<p style='color:#444; font-family:IBM Plex Mono,monospace; font-size:12px; letter-spacing:2px;'>LAST.FM · ETL PIPELINE · EDA</p>", unsafe_allow_html=True)
st.markdown("---")

col_in, col_btn = st.columns([5, 1])
with col_in:
    artist_input = st.text_input("", placeholder="Enter an artist — e.g. Radiohead", label_visibility="collapsed")
with col_btn:
    fetch_btn = st.button("▶  Fetch", use_container_width=True)

if "data_loaded" not in st.session_state:
    st.session_state.data_loaded = False

if fetch_btn and artist_input.strip():
    with st.spinner("Fetching from Last.fm (this takes ~45s on first run, instant after caching)…"):
        artist = run_pipeline(artist_input.strip())
    if not artist:
        st.error("Artist not found.")
    else:
        st.success(f"✓  Loaded data for: **{artist}** + 10 similar artists")
        st.session_state.data_loaded = True

# ── Dashboard ───
if st.session_state.data_loaded:
    conn = sqlite3.connect("data/music.db")
    raw_df   = pd.read_sql("SELECT * FROM tracks_raw",   conn)
    clean_df = pd.read_sql("SELECT * FROM tracks_clean", conn)
    conn.close()

    has_duration = clean_df["duration_sec"].gt(0).any()
    has_tags     = clean_df["tags"].str.len().gt(0).any()
    seed_artist  = clean_df["artist_name"].iloc[0]

    # ── KPIs ──
    st.markdown("<div class='section-header'>Overview</div>", unsafe_allow_html=True)
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Tracks",   f"{len(clean_df):,}")
    k2.metric("Artists",        f"{clean_df['artist_name'].nunique()}")
    k3.metric("Avg Playcount",  f"{clean_df['playcount'].mean():,.0f}")
    k4.metric("Avg Listeners",  f"{clean_df['listeners'].mean():,.0f}")
    k5.metric("Top Track",      clean_df.sort_values('playcount', ascending=False).iloc[0]['track_name'])

    # ── Tabs ───
    tabs = st.tabs(["📊 Charts", "🎸 By Artist", "🏷️ Genres", "📋 Data"])

    # ── TAB 1: Charts ───
    with tabs[0]:

        # Top 15 tracks
        st.markdown("<div class='section-header'>Top 15 Tracks by Playcount</div>", unsafe_allow_html=True)
        top15 = clean_df.sort_values("playcount", ascending=False).head(15)
        fig = px.bar(top15, x="playcount", y="track_name", color="artist_name",
                     orientation="h", color_discrete_sequence=PALETTE,
                     hover_data=["listeners", "plays_per_listener"],
                     labels={"playcount":"Playcount","track_name":"","artist_name":"Artist"})
        fig.update_layout(yaxis=dict(categoryorder="total ascending"))
        st.plotly_chart(L(fig, height=500), use_container_width=True)

        # Listeners vs Playcount scatter
        st.markdown("<div class='section-header'>Listeners vs Playcount</div>", unsafe_allow_html=True)
        fig2 = px.scatter(clean_df, x="listeners", y="playcount",
                          color="artist_name", size="plays_per_listener",
                          size_max=25, opacity=0.8,
                          hover_data=["track_name","plays_per_listener"],
                          color_discrete_sequence=PALETTE,
                          labels={"artist_name":"Artist"})
        st.plotly_chart(L(fig2, height=440), use_container_width=True)

        # Plays per listener (engagement) — top 20
        st.markdown("<div class='section-header'>Most Replayed Tracks (Plays per Listener)</div>", unsafe_allow_html=True)
        top_engaged = clean_df.sort_values("plays_per_listener", ascending=False).head(20)
        fig3 = px.bar(top_engaged, x="plays_per_listener", y="track_name",
                      color="artist_name", orientation="h",
                      color_discrete_sequence=PALETTE,
                      labels={"plays_per_listener":"Avg Replays per Listener","track_name":""})
        fig3.update_layout(yaxis=dict(categoryorder="total ascending"))
        st.plotly_chart(L(fig3, height=500), use_container_width=True)

        # Distributions side by side
        st.markdown("<div class='section-header'>Distributions</div>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            fh1 = px.histogram(clean_df, x="playcount", nbins=35, color="artist_name",
                               barmode="overlay", opacity=0.72,
                               color_discrete_sequence=PALETTE, title="Playcount Distribution")
            st.plotly_chart(L(fh1, height=320), use_container_width=True)
        with c2:
            fh2 = px.histogram(clean_df, x="listeners", nbins=35, color="artist_name",
                               barmode="overlay", opacity=0.72,
                               color_discrete_sequence=PALETTE, title="Listeners Distribution")
            st.plotly_chart(L(fh2, height=320), use_container_width=True)

        if has_duration:
            st.markdown("<div class='section-header'>Track Duration Distribution</div>", unsafe_allow_html=True)
            c3, c4 = st.columns(2)
            with c3:
                fd = px.histogram(clean_df[clean_df["duration_sec"]>0], x="duration_sec",
                                  nbins=30, color="artist_name", barmode="overlay",
                                  opacity=0.75, color_discrete_sequence=PALETTE,
                                  title="Duration (seconds)")
                st.plotly_chart(L(fd, height=320), use_container_width=True)
            with c4:
                fb = px.bar(
                    clean_df[clean_df["duration_bucket"] != "unknown"]["duration_bucket"]
                    .value_counts().reset_index().rename(columns={"index":"bucket","duration_bucket":"count"}),
                    x="duration_bucket", y="count",
                    color_discrete_sequence=["#4ECDC4"],
                    title="Duration Buckets",
                    labels={"duration_bucket":"Bucket","count":"Tracks"},
                )
                st.plotly_chart(L(fb, height=320), use_container_width=True)

        # Correlation heatmap
        st.markdown("<div class='section-header'>Correlation Heatmap</div>", unsafe_allow_html=True)
        corr_cols = ["playcount","listeners","rank","plays_per_listener"]
        if has_duration:
            corr_cols.append("duration_sec")
        corr = clean_df[corr_cols].corr()
        fc = px.imshow(corr, text_auto=".2f",
                       color_continuous_scale=[[0,"#1a1a2e"],[0.5,"#4ECDC4"],[1,"#FFE66D"]],
                       zmin=-1, zmax=1, title="Pearson Correlation")
        st.plotly_chart(L(fc, height=400), use_container_width=True)

    # ── TAB 2: By Artist ──
    with tabs[1]:
        artist_stats = (
            clean_df.groupby("artist_name")
            .agg(
                avg_playcount=("playcount","mean"),
                avg_listeners=("listeners","mean"),
                avg_ppl=("plays_per_listener","mean"),
                track_count=("track_name","count"),
            )
            .reset_index()
            .sort_values("avg_playcount", ascending=False)
        )

        st.markdown("<div class='section-header'>Artist Comparison</div>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            fa1 = px.bar(artist_stats, x="artist_name", y="avg_playcount",
                         color="artist_name", color_discrete_sequence=PALETTE,
                         title="Avg Playcount per Artist",
                         labels={"avg_playcount":"Avg Playcount","artist_name":""})
            fa1.update_layout(showlegend=False, xaxis_tickangle=-30)
            st.plotly_chart(L(fa1, height=360), use_container_width=True)
        with c2:
            fa2 = px.bar(artist_stats, x="artist_name", y="avg_listeners",
                         color="artist_name", color_discrete_sequence=PALETTE,
                         title="Avg Listeners per Artist",
                         labels={"avg_listeners":"Avg Listeners","artist_name":""})
            fa2.update_layout(showlegend=False, xaxis_tickangle=-30)
            st.plotly_chart(L(fa2, height=360), use_container_width=True)

        st.markdown("<div class='section-header'>Engagement — Avg Replays per Listener</div>", unsafe_allow_html=True)
        fa3 = px.bar(artist_stats.sort_values("avg_ppl", ascending=False),
                     x="artist_name", y="avg_ppl",
                     color="artist_name", color_discrete_sequence=PALETTE,
                     title="Which artist's fans replay tracks most?",
                     labels={"avg_ppl":"Avg Plays / Listener","artist_name":""})
        fa3.update_layout(showlegend=False, xaxis_tickangle=-30)
        st.plotly_chart(L(fa3, height=360), use_container_width=True)

        # Box plots
        st.markdown("<div class='section-header'>Spread of Playcount & Listeners per Artist</div>", unsafe_allow_html=True)
        c3, c4 = st.columns(2)
        with c3:
            fb1 = px.box(clean_df, x="artist_name", y="playcount",
                         color="artist_name", points="outliers",
                         color_discrete_sequence=PALETTE, title="Playcount Spread")
            fb1.update_layout(showlegend=False, xaxis_tickangle=-30)
            st.plotly_chart(L(fb1, height=360), use_container_width=True)
        with c4:
            fb2 = px.box(clean_df, x="artist_name", y="listeners",
                         color="artist_name", points="outliers",
                         color_discrete_sequence=PALETTE, title="Listeners Spread")
            fb2.update_layout(showlegend=False, xaxis_tickangle=-30)
            st.plotly_chart(L(fb2, height=360), use_container_width=True)

        # Rank vs playcount for seed artist
        seed_df = clean_df[clean_df["artist_name"] == seed_artist].sort_values("rank")
        if seed_df["rank"].nunique() > 1:
            st.markdown(f"<div class='section-header'>{seed_artist} — Rank vs Playcount</div>", unsafe_allow_html=True)
            fl = px.line(seed_df, x="rank", y="playcount", markers=True,
                         hover_data=["track_name"],
                         color_discrete_sequence=["#FF6B6B"],
                         title=f"{seed_artist}: playcount drop-off by chart rank")
            st.plotly_chart(L(fl, height=340), use_container_width=True)

    # ── TAB 3: Genres ──
    with tabs[2]:
        if not has_tags:
            st.info("No genre tag data available for this dataset.")
        else:
            st.markdown("<div class='section-header'>Top Genres Across All Artists</div>", unsafe_allow_html=True)
            genre_df = get_top_genres(clean_df, top_n=20)
            fg1 = px.bar(genre_df, x="count", y="genre", orientation="h",
                         color="count", color_continuous_scale=["#1a1a2e","#4ECDC4","#FFE66D"],
                         title="Most Common Genre Tags",
                         labels={"count":"Tag Count","genre":""})
            fg1.update_layout(yaxis=dict(categoryorder="total ascending"), coloraxis_showscale=False)
            st.plotly_chart(L(fg1, height=520), use_container_width=True)

            # Top genre per artist
            st.markdown("<div class='section-header'>Top Genre Tag per Artist</div>", unsafe_allow_html=True)
            top_tag_df = (
                clean_df[clean_df["top_tag"] != ""]
                .groupby(["artist_name","top_tag"])
                .size()
                .reset_index(name="count")
                .sort_values("count", ascending=False)
                .groupby("artist_name")
                .head(5)
            )
            fg2 = px.bar(top_tag_df, x="count", y="artist_name",
                         color="top_tag", orientation="h",
                         color_discrete_sequence=PALETTE,
                         title="Top 5 Genre Tags per Artist",
                         labels={"count":"Tag Occurrences","artist_name":"","top_tag":"Tag"})
            st.plotly_chart(L(fg2, height=460), use_container_width=True)

    # ── TAB 4: Data ────────────────────────────────────────────────────────────
    with tabs[3]:
        view = st.radio("Table", ["Cleaned", "Raw"], horizontal=True)
        df_show = clean_df if view == "Cleaned" else raw_df

        st.markdown(f"<div class='section-header'>{view} Data — {len(df_show):,} rows</div>", unsafe_allow_html=True)

        # Filters
        fc1, fc2 = st.columns(2)
        with fc1:
            artist_filter = st.multiselect("Filter by artist", options=sorted(df_show["artist_name"].unique()), default=[])
        with fc2:
            if view == "Cleaned":
                tier_filter = st.multiselect("Filter by playcount tier", options=["low","mid","high"], default=[])
            else:
                tier_filter = []

        filtered = df_show.copy()
        if artist_filter:
            filtered = filtered[filtered["artist_name"].isin(artist_filter)]
        if tier_filter and "playcount_tier" in filtered.columns:
            filtered = filtered[filtered["playcount_tier"].isin(tier_filter)]

        st.dataframe(filtered, use_container_width=True, height=420)

        col_d1, col_d2 = st.columns(2)
        with col_d1:
            st.download_button(
                "⬇  Download Cleaned CSV",
                clean_df.to_csv(index=False),
                file_name="music_clean.csv",
                mime="text/csv",
            )
        with col_d2:
            st.download_button(
                "⬇  Download Raw CSV",
                raw_df.to_csv(index=False),
                file_name="music_raw.csv",
                mime="text/csv",
            )

else:
    st.markdown("""
    <div style='text-align:center; padding:80px 0; color:#222;'>
        <div style='font-size:52px; margin-bottom:16px;'>🎵</div>
        <div style='font-family:IBM Plex Mono,monospace; font-size:12px; letter-spacing:3px; text-transform:uppercase; color:#444;'>
            Enter an artist above to begin
        </div>
    </div>
    """, unsafe_allow_html=True)