import html
import json
from datetime import date
from pathlib import Path
from textwrap import shorten

import streamlit as st

from movie_catalog import Movie, TMDbError, fetch_genres, fetch_movie_page


st.set_page_config(page_title="CineMatch", layout="wide")


PREFERENCES_PATH = Path(__file__).with_name("preferences.json")
TMDB_LOGO_URL = (
    "https://www.themoviedb.org/assets/v4/logos/v2/"
    "blue_short-8e7b30f73a4020692ccca9c88bafe5dcb6f8a62a4c6bc55cd9ba82bb2cd95f6c.svg"
)
APP_CSS = """
<style>
.st-key-movie_grid .stHorizontalBlock {
    display: grid !important;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 215px), 1fr));
    gap: 1rem !important;
    align-items: stretch !important;
    width: 100% !important;
}
.st-key-movie_grid .stColumn {
    display: flex !important;
    flex-direction: column !important;
    flex: none !important;
    width: auto !important;
    min-width: 0 !important;
    max-width: none !important;
    align-self: stretch !important;
}
.st-key-movie_grid .stColumn > * {
    flex: 1 1 auto !important;
    display: flex !important;
    flex-direction: column !important;
    min-width: 0 !important;
}
.st-key-movie_grid .stColumn > * > * {
    flex: 1 1 auto !important;
}
.st-key-movie_grid [class*="st-key-movie_card_"] {
    flex: 1 1 auto !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 0.5rem !important;
}
.st-key-movie_grid [class*="st-key-movie_card_"] > div:last-child {
    margin-top: auto !important;
}
.movie-title {
    margin: 0 !important;
    font-weight: 600;
    line-height: 1.3;
    min-height: 2.6em;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}
.movie-overview {
    margin: 0 !important;
    line-height: 1.5;
    display: -webkit-box;
    -webkit-line-clamp: 4;
    -webkit-box-orient: vertical;
    overflow: hidden;
}
</style>
"""


@st.cache_data(ttl=3600, show_spinner=False)
def cached_genres():
    return fetch_genres()


@st.cache_data(ttl=900, show_spinner=False)
def cached_movie_page(
    page: int,
    genre_ids: tuple[int, ...],
    year_start: int,
    year_end: int,
    minimum_rating: float,
    sort_order: str,
    title_query: str,
) -> tuple[list[Movie], int]:
    return fetch_movie_page(
        page=page,
        genre_ids=genre_ids,
        year_start=year_start,
        year_end=year_end,
        minimum_rating=minimum_rating,
        sort_order=sort_order,
        title_query=title_query,
    )


def load_preferences(available_genres: set[str]) -> dict[str, list[str]]:
    try:
        preferences = json.loads(PREFERENCES_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"favorite_genres": [], "watched_movies": []}
    except (OSError, json.JSONDecodeError) as error:
        st.error(f"Could not load preferences: {error}")
        st.stop()

    if not isinstance(preferences, dict):
        st.error("preferences.json must contain a JSON object.")
        st.stop()

    favorite_genres = preferences.get("favorite_genres", [])
    watched_movies = preferences.get("watched_movies", [])
    if (
        not isinstance(favorite_genres, list)
        or not all(isinstance(genre, str) for genre in favorite_genres)
        or not isinstance(watched_movies, list)
        or not all(isinstance(title, str) for title in watched_movies)
    ):
        st.error("preferences.json has an invalid format.")
        st.stop()

    return {
        "favorite_genres": [
            genre for genre in favorite_genres if genre in available_genres
        ],
        "watched_movies": list(dict.fromkeys(watched_movies)),
    }


def save_preferences() -> None:
    try:
        PREFERENCES_PATH.write_text(
            json.dumps(
                {
                    "favorite_genres": st.session_state["favorite_genres"],
                    "watched_movies": st.session_state["watched_movies"],
                },
                indent=2,
            ),
            encoding="utf-8",
        )
    except OSError as error:
        st.session_state["preferences_error"] = str(error)
    else:
        st.session_state.pop("preferences_error", None)


def toggle_watched(movie_id: int, title: str) -> None:
    watched_movies = set(st.session_state["watched_movies"])
    if st.session_state[f"watched_{movie_id}"]:
        watched_movies.add(title)
    else:
        watched_movies.discard(title)
    st.session_state["watched_movies"] = sorted(
        watched_movies, key=str.casefold
    )
    save_preferences()


st.markdown(APP_CSS, unsafe_allow_html=True)
st.title("CineMatch")
st.write("Find movies using current data from The Movie Database.")

try:
    genres = cached_genres()
except TMDbError as error:
    st.error(str(error))
    st.info(
        "Create an API Read Access Token in your TMDb account settings, "
        "then set it as TMDB_READ_ACCESS_TOKEN before starting CineMatch."
    )
    st.markdown("[Open TMDb API settings](https://www.themoviedb.org/settings/api)")
    st.stop()

genre_names_by_id = {genre["id"]: genre["name"] for genre in genres}
available_genres = set(genre_names_by_id.values())

if "favorite_genres" not in st.session_state:
    saved_preferences = load_preferences(available_genres)
    st.session_state["favorite_genres"] = saved_preferences["favorite_genres"]
    st.session_state["watched_movies"] = saved_preferences["watched_movies"]

current_year = date.today().year
with st.sidebar:
    st.header("Filters")
    st.multiselect(
        "Genres",
        sorted(available_genres),
        key="favorite_genres",
        help="Choose one or more genres. Leave empty to include all genres.",
        on_change=save_preferences,
    )
    year_start, year_end = st.slider(
        "Release-year range",
        min_value=1888,
        max_value=current_year,
        value=(1888, current_year),
        key="year_range",
    )
    st.text_input("Search by title", key="title_search")
    minimum_rating = st.slider(
        "Minimum rating",
        min_value=0.0,
        max_value=10.0,
        value=7.0,
        step=0.1,
        key="minimum_rating",
    )
    sort_order = st.selectbox(
        "Sort by", ["Highest rated", "Newest"], key="sort_order"
    )
    hide_watched = st.checkbox("Hide watched movies", value=True)

selected_genres = st.session_state["favorite_genres"]
selected_genre_ids = tuple(
    sorted(
        genre_id
        for genre_id, genre_name in genre_names_by_id.items()
        if genre_name in selected_genres
    )
)
title_query = st.session_state["title_search"].strip()
filter_signature = (
    selected_genre_ids,
    year_start,
    year_end,
    title_query.casefold(),
    minimum_rating,
    sort_order,
    hide_watched,
    tuple(st.session_state["watched_movies"]),
)
if st.session_state.get("filter_signature") != filter_signature:
    st.session_state["filter_signature"] = filter_signature
    st.session_state["result_page"] = 1

try:
    with st.spinner("Loading movies from TMDb..."):
        first_page, total_pages = cached_movie_page(
            page=1,
            genre_ids=selected_genre_ids,
            year_start=year_start,
            year_end=year_end,
            minimum_rating=minimum_rating,
            sort_order=sort_order,
            title_query=title_query,
        )
except TMDbError as error:
    st.error(f"Could not load movies: {error}")
    st.stop()

total_pages = max(1, total_pages)
st.session_state["result_page"] = min(
    st.session_state.get("result_page", 1), total_pages
)
if total_pages > 1:
    with st.sidebar:
        page = st.number_input(
            "Results page",
            min_value=1,
            max_value=total_pages,
            key="result_page",
        )
else:
    page = 1

if page == 1:
    movies = first_page
else:
    try:
        movies, _ = cached_movie_page(
            page=page,
            genre_ids=selected_genre_ids,
            year_start=year_start,
            year_end=year_end,
            minimum_rating=minimum_rating,
            sort_order=sort_order,
            title_query=title_query,
        )
    except TMDbError as error:
        st.error(f"Could not load movies: {error}")
        st.stop()

with st.sidebar:
    st.markdown("---")
    st.markdown(
        f'<a href="https://www.themoviedb.org/" target="_blank">'
        f'<img src="{TMDB_LOGO_URL}" alt="The Movie Database" width="120"></a>',
        unsafe_allow_html=True,
    )
    st.caption(
        "This product uses the TMDB API but is not endorsed or certified by TMDB."
    )

if "preferences_error" in st.session_state:
    st.error(f"Could not save preferences: {st.session_state['preferences_error']}")

watched_titles = set(st.session_state["watched_movies"])
visible_movies = [
    movie
    for movie in movies
    if not hide_watched or movie["title"] not in watched_titles
]

st.caption(
    f"Page {page} of {total_pages}. Movie data and images provided by TMDb."
)
if visible_movies:
    st.subheader(f"{len(visible_movies)} movie(s)")
    with st.container(key="movie_grid"):
        columns = st.columns(len(visible_movies), gap="medium")
        for column, movie in zip(columns, visible_movies):
            with column:
                with st.container(border=True, key=f"movie_card_{movie['id']}"):
                    if movie["poster_path"]:
                        st.image(
                            f"https://image.tmdb.org/t/p/w342{movie['poster_path']}",
                            width="stretch",
                            alt=f"Poster for {movie['title']}",
                        )
                    else:
                        st.caption("No poster available.")
                    st.markdown(
                        f'<p class="movie-title">'
                        f"{html.escape(movie['title'])}</p>",
                        unsafe_allow_html=True,
                    )
                    movie_year = (
                        str(movie["year"]) if movie["year"] else "Year unknown"
                    )
                    movie_genres = ", ".join(
                        genre_names_by_id[genre_id]
                        for genre_id in movie["genre_ids"]
                        if genre_id in genre_names_by_id
                    )
                    st.caption(
                        f"{movie_year} · {movie_genres or 'Genre unavailable'} · "
                        f"Rating: {movie['rating']:.1f}/10"
                    )
                    if movie["overview"]:
                        st.markdown(
                            f'<p class="movie-overview">'
                            f"{html.escape(shorten(movie['overview'], width=240, placeholder='...'))}"
                            f"</p>",
                            unsafe_allow_html=True,
                        )
                    else:
                        st.caption("No summary available.")
                    st.checkbox(
                        "Watched",
                        value=movie["title"] in watched_titles,
                        key=f"watched_{movie['id']}",
                        on_change=toggle_watched,
                        args=(movie["id"], movie["title"]),
                    )
else:
    st.info("No movies match those filters. Try changing the genre, year, or rating.")
