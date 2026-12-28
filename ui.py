import streamlit as st

movies = [
    {"title": "Interstellar", "year": 2014, "genre": "Science Fiction", "rating": 8.7},
        {"title": "The Dark Knight", "year": 2008, "genre": "Action", "rating": 9.0},
        {"title": "Pulp Fiction", "year": 1994, "genre": "Crime", "rating": 8.9},
        {"title": "The Shawshank Redemption", "year": 1994, "genre": "Drama", "rating": 9.3},
        {"title": "Inception", "year": 2010, "genre": "Science Fiction", "rating": 8.8},
        {"title": "The Godfather", "year": 1972, "genre": "Crime", "rating": 9.2},
        {"title": "Forrest Gump", "year": 1994, "genre": "Drama", "rating": 8.8},
        {"title": "The Grand Budapest Hotel", "year": 2014, "genre": "Comedy", "rating": 8.1},
        {"title": "Get Out", "year": 2017, "genre": "Horror", "rating": 7.8},
        {"title": "The Notebook", "year": 2004, "genre": "Romance", "rating": 7.8},
        {"title": "Gone Girl", "year": 2014, "genre": "Thriller", "rating": 8.1},
        {"title": "Spirited Away", "year": 2001, "genre": "Animation", "rating": 8.6},
        {"title": "The Lord of the Rings: The Fellowship of the Ring", "year": 2001, "genre": "Adventure", "rating": 8.9},
        {"title": "Knives Out", "year": 2019, "genre": "Comedy", "rating": 7.9},
        {"title": "Coco", "year": 2017, "genre": "Animation", "rating": 8.4}
    ]


available_genres = sorted({movie["genre"] for movie in movies})



st.title("🎬 CineMatch")
st.write("Choose genres and a minimum rating to find a movie.")

available_genres = sorted({movie["genre"] for movie in movies})

selected_genres = st.multiselect(
    "Choose one or more genres",
    available_genres
)

minimum_rating = st.slider(
    "Minimum rating",
    min_value=0.0,
    max_value=10.0,
    value=7.0,
    step=0.1
)

if st.button("Find movies"):
    matches = [
        movie for movie in movies
        if movie["genre"] in selected_genres
        and movie["rating"] >= minimum_rating
    ]

    matches.sort(key=lambda movie: movie["rating"], reverse=True)

    if matches:
        st.subheader(f"Found {len(matches)} movie(s)")
        for movie in matches:
            st.write(
                f"**{movie['title']}** ({movie['year']}) — "
                f"{movie['genre']} — ⭐ {movie['rating']}"
            )
    else:
        st.info("No movies match those filters. Try choosing more genres or lowering the rating.")
