import json
from pathlib import Path

import streamlit as st

movies = [
    {"title": "Interstellar", "year": 2014, "genre": "Science Fiction", "rating": 8.7, "director": "Christopher Nolan"},
    {"title": "The Dark Knight", "year": 2008, "genre": "Action", "rating": 9.0, "director": "Christopher Nolan"},
    {"title": "Pulp Fiction", "year": 1994, "genre": "Crime", "rating": 8.9, "director": "Quentin Tarantino"},
    {"title": "The Shawshank Redemption", "year": 1994, "genre": "Drama", "rating": 9.3, "director": "Frank Darabont"},
    {"title": "Inception", "year": 2010, "genre": "Science Fiction", "rating": 8.8, "director": "Christopher Nolan"},
    {"title": "The Godfather", "year": 1972, "genre": "Crime", "rating": 9.2, "director": "Francis Ford Coppola"},
    {"title": "Forrest Gump", "year": 1994, "genre": "Drama", "rating": 8.8, "director": "Robert Zemeckis"},
    {"title": "The Grand Budapest Hotel", "year": 2014, "genre": "Comedy", "rating": 8.1, "director": "Wes Anderson"},
    {"title": "Get Out", "year": 2017, "genre": "Horror", "rating": 7.8, "director": "Jordan Peele"},
    {"title": "The Notebook", "year": 2004, "genre": "Romance", "rating": 7.8, "director": "Nick Cassavetes"},
    {"title": "Gone Girl", "year": 2014, "genre": "Thriller", "rating": 8.1, "director": "David Fincher"},
    {"title": "Spirited Away", "year": 2001, "genre": "Animation", "rating": 8.6, "director": "Hayao Miyazaki"},
    {"title": "The Lord of the Rings: The Fellowship of the Ring", "year": 2001, "genre": "Adventure", "rating": 8.9, "director": "Peter Jackson"},
    {"title": "Knives Out", "year": 2019, "genre": "Comedy", "rating": 7.9, "director": "Rian Johnson"},
    {"title": "Coco", "year": 2017, "genre": "Animation", "rating": 8.4, "director": "Lee Unkrich"},
]

preferences_path = Path(__file__).with_name("preferences.json")
available_genres = sorted({movie["genre"] for movie in movies})
movie_titles = [movie["title"] for movie in movies]


def load_preferences():
    try:
        preferences = json.loads(preferences_path.read_text(encoding="utf-8"))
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
        "favorite_genres": [genre for genre in favorite_genres if genre in available_genres],
        "watched_movies": [title for title in watched_movies if title in movie_titles],
    }


def save_preferences():
    try:
        preferences_path.write_text(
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


if "favorite_genres" not in st.session_state:
    saved_preferences = load_preferences()
    st.session_state["favorite_genres"] = saved_preferences["favorite_genres"]
    st.session_state["watched_movies"] = saved_preferences["watched_movies"]

st.title("CineMatch")
st.write("Filter movies by genre, year, title, and rating.")

with st.sidebar:
    st.header("Filters")
    st.multiselect(
        "Favorite genres",
        available_genres,
        key="favorite_genres",
        help="Selected genres are saved in preferences.json.",
        on_change=save_preferences,
    )
    st.slider(
        "Release-year range",
        min_value=min(movie["year"] for movie in movies),
        max_value=max(movie["year"] for movie in movies),
        value=(min(movie["year"] for movie in movies), max(movie["year"] for movie in movies)),
        key="year_range",
    )
    st.text_input("Search by title", key="title_search")
    st.slider(
        "Minimum rating",
        min_value=0.0,
        max_value=10.0,
        value=7.0,
        step=0.1,
        key="minimum_rating",
    )
    st.selectbox("Sort by", ["Highest rated", "Newest"], key="sort_order")
    st.multiselect(
        "Watched movies",
        movie_titles,
        key="watched_movies",
        help="Your watched list is saved in preferences.json.",
        on_change=save_preferences,
    )
    hide_watched = st.checkbox("Hide watched movies", value=True)

if "preferences_error" in st.session_state:
    st.error(f"Could not save preferences: {st.session_state['preferences_error']}")

selected_genres = st.session_state["favorite_genres"]
watched_movies = set(st.session_state["watched_movies"])
year_min, year_max = st.session_state["year_range"]
title_search = st.session_state["title_search"].casefold().strip()
minimum_rating = st.session_state["minimum_rating"]

matches = [
    movie
    for movie in movies
    if (not selected_genres or movie["genre"] in selected_genres)
    and year_min <= movie["year"] <= year_max
    and title_search in movie["title"].casefold()
    and movie["rating"] >= minimum_rating
    and (not hide_watched or movie["title"] not in watched_movies)
]

if st.session_state["sort_order"] == "Highest rated":
    matches.sort(key=lambda movie: (movie["rating"], movie["year"]), reverse=True)
else:
    matches.sort(key=lambda movie: (movie["year"], movie["rating"]), reverse=True)

if matches:
    st.subheader(f"Found {len(matches)} movie(s)")
    for movie in matches:
        st.markdown(f"**{movie['title']}** ({movie['year']})")
        st.caption(
            f"{movie['genre']} · ⭐ {movie['rating']} · Directed by {movie['director']}"
        )
else:
    st.info("No movies match those filters. Try widening the year range or lowering the rating.")
