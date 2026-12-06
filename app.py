import html

import numpy as np
import streamlit as st
from training import movies, new_df, similarity


st.set_page_config(
    page_title="CineMatch | Movie recommendations",
    page_icon="C",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

    :root {
        --ink: #f5f3ef;
        --muted: #a7a5ad;
        --accent: #c4f06b;
        --panel: #17181d;
        --line: rgba(255, 255, 255, .09);
    }

    .stApp {
        background:
            radial-gradient(ellipse at 82% 4%, rgba(196, 240, 107, .09), transparent 32%),
            radial-gradient(ellipse at 0% 40%, rgba(110, 82, 176, .11), transparent 35%),
            #101114;
        color: var(--ink);
        font-family: 'DM Sans', sans-serif;
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stMain"] > div { padding-top: 2rem; }
    .block-container { max-width: 1120px; padding: 1.5rem 2rem 5rem; }

    .brand {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.05rem;
        font-weight: 700;
        letter-spacing: -.04em;
        color: var(--ink);
    }
    .brand span { color: var(--accent); }
    .eyebrow {
        color: var(--accent);
        font-size: .73rem;
        font-weight: 700;
        letter-spacing: .15em;
        text-transform: uppercase;
        margin: 3.2rem 0 1rem;
    }
    .hero-title {
        color: var(--ink);
        font: 600 clamp(2.8rem, 7vw, 5.5rem)/.98 'Space Grotesk', sans-serif;
        letter-spacing: -.075em;
        margin: 0;
        max-width: 820px;
    }
    .hero-title em { color: var(--accent); font-style: normal; }
    .hero-copy {
        color: var(--muted);
        font-size: 1.06rem;
        line-height: 1.7;
        margin: 1.25rem 0 2.2rem;
        max-width: 580px;
    }
    .section-heading {
        color: var(--ink);
        font: 600 1.75rem 'Space Grotesk', sans-serif;
        letter-spacing: -.045em;
        margin: .4rem 0 .25rem;
    }
    .section-copy { color: var(--muted); font-size: .92rem; margin-bottom: 1.3rem; }
    .movie-card {
        height: 100%;
        min-height: 250px;
        overflow: hidden;
        position: relative;
        background: linear-gradient(145deg, var(--card-glow), #1a1b21 58%);
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 1.35rem;
        margin-bottom: 1rem;
    }
    .movie-card:after {
        content: '';
        position: absolute;
        width: 180px;
        height: 180px;
        right: -80px;
        top: -90px;
        border: 1px solid rgba(255,255,255,.12);
        border-radius: 50%;
        box-shadow: 0 0 0 22px rgba(255,255,255,.025), 0 0 0 45px rgba(255,255,255,.02);
        pointer-events: none;
    }
    .card-index {
        color: var(--accent);
        font-size: .7rem;
        font-weight: 700;
        letter-spacing: .15em;
        text-transform: uppercase;
        margin-bottom: 2.3rem;
    }
    .card-title {
        color: var(--ink);
        font: 600 1.35rem/1.2 'Space Grotesk', sans-serif;
        letter-spacing: -.035em;
        margin: 0 0 .75rem;
        max-width: 90%;
    }
    .card-genres { color: var(--accent); font-size: .75rem; margin-bottom: .85rem; }
    .card-overview {
        color: #b8b7bd;
        font-size: .82rem;
        line-height: 1.55;
        margin: 0;
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }
    .empty-state {
        color: var(--muted);
        text-align: center;
        padding: 2rem;
        background: rgba(255,255,255,.025);
        border: 1px dashed var(--line);
        border-radius: 18px;
    }
    div[data-testid="stSelectbox"] label {
        color: #dedde2;
        font-weight: 600;
    }
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background: #17181d;
        border-color: rgba(255,255,255,.14);
        border-radius: 11px;
        min-height: 48px;
    }
    div.stButton > button {
        background: var(--accent);
        border: 0;
        border-radius: 11px;
        color: #15170f;
        font-weight: 700;
        min-height: 48px;
        transition: transform .18s ease, background .18s ease;
        width: 100%;
    }
    div.stButton > button:hover {
        background: #d3fb80;
        color: #15170f;
        transform: translateY(-1px);
    }
    div.stButton > button:focus { box-shadow: 0 0 0 2px #101114, 0 0 0 4px var(--accent); }
    hr { border-color: var(--line); margin: 2.3rem 0 1.25rem; }
    .footer { color: #777780; font-size: .78rem; text-align: center; }
    @media (max-width: 640px) {
        .block-container { padding: 1rem 1rem 3rem; }
        .eyebrow { margin-top: 2.5rem; }
        .hero-copy { font-size: .98rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="brand">CINE<span>MATCH</span></div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="eyebrow">A better kind of movie night</div>
    <h1 class="hero-title">Find your next<br><em>favorite film.</em></h1>
    <p class="hero-copy">
        Pick a movie you love. We'll find five more with a similar mix of story,
        genres, and people behind the camera.
    </p>
    """,
    unsafe_allow_html=True,
)

movie_titles = sorted(new_df["title"].dropna().unique().tolist())
genres = sorted({genre for movie_genres in movies["genres"] for genre in movie_genres})
genre_options = ["All genres"] + genres


def display_genre(genre):
    return {"ScienceFiction": "Science Fiction", "TVMovie": "TV Movie"}.get(genre, genre)


def get_recommendations(movie, genre=None):
    movie_positions = np.flatnonzero(new_df["title"].to_numpy() == movie)
    if not movie_positions.size:
        return []

    movie_index = int(movie_positions[0])
    ranked_movies = sorted(
        enumerate(similarity[movie_index]),
        reverse=True,
        key=lambda item: item[1],
    )
    recommendations = []
    for index, _ in ranked_movies:
        if index == movie_index:
            continue
        if genre and genre not in movies.iloc[index]["genres"]:
            continue
        recommendations.append(new_df.iloc[index]["title"])
        if len(recommendations) == 5:
            break
    return recommendations


st.markdown("#### Pick a film you already love")
search_col, genre_col, button_col = st.columns([3, 2, 1])
with search_col:
    selected_movie = st.selectbox(
        "Choose a movie to get started",
        movie_titles,
        key="movie_search",
    )
with genre_col:
    selected_genre = st.selectbox(
        "Filter by genre",
        genre_options,
        format_func=display_genre,
        key="genre_filter",
    )
with button_col:
    find_movies = st.button("Find my films", use_container_width=True)

if "recommendations" not in st.session_state:
    st.session_state.recommendations = None

if find_movies:
    if selected_movie:
        genre_filter = None if selected_genre == "All genres" else selected_genre
        st.session_state.recommendations = (
            selected_movie,
            genre_filter,
            get_recommendations(selected_movie, genre_filter),
        )
    else:
        st.session_state.recommendations = None
        st.warning("Choose a movie first to discover recommendations.")

if st.session_state.recommendations:
    result = st.session_state.recommendations
    if len(result) == 2:
        source_movie, recommended_titles = result
        selected_genre_filter = None
    else:
        source_movie, selected_genre_filter, recommended_titles = result

    genre_heading = (
        f" in {html.escape(display_genre(selected_genre_filter))}"
        if selected_genre_filter
        else ""
    )
    st.markdown(
        f'<div class="eyebrow">Because you picked {html.escape(source_movie)}</div>'
        f'<h2 class="section-heading">Your next picks{genre_heading}</h2>'
        '<p class="section-copy">A lineup ranked by similarity and matched to your genre filter.</p>',
        unsafe_allow_html=True,
    )

    if recommended_titles:
        movie_info = movies.drop_duplicates("title").set_index("title")
        columns = st.columns(3, gap="medium")
        palette = ["#4c465f", "#3d554b", "#5a433d", "#394c5d", "#5a5140"]
        for index, title in enumerate(recommended_titles):
            details = movie_info.loc[title] if title in movie_info.index else None
            movie_genres = ", ".join(details["genres"]) if details is not None else ""
            overview = " ".join(details["overview"]) if details is not None else ""
            if not overview:
                overview = "A great next pick based on the themes and storytelling you enjoy."

            with columns[index % len(columns)]:
                st.markdown(
                    f"""
                    <article class="movie-card" style="--card-glow: {palette[index % len(palette)]}">
                        <div class="card-index">MATCH 0{index + 1}</div>
                        <h3 class="card-title">{html.escape(title)}</h3>
                        <div class="card-genres">{html.escape(movie_genres) if movie_genres else "FEATURED FILM"}</div>
                        <p class="card-overview">{html.escape(overview)}</p>
                    </article>
                    """,
                    unsafe_allow_html=True,
                )
    else:
        st.markdown(
            '<div class="empty-state">No recommendations match this genre. Try another filter.</div>',
            unsafe_allow_html=True,
        )
else:
    st.markdown(
        """
        <div class="empty-state">
            Select a film above and your next movie-night lineup will show up here.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<hr><div class='footer'>CineMatch | Thoughtful picks for your next movie night</div>", unsafe_allow_html=True)
