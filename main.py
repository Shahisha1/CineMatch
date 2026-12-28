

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

genres = {
    genre.strip().lower()
    for genre in input("What genres would you like? (separate with commas) ").split(",")
    if genre.strip()
}
while True:
    try:
        minimum_rating = float(input("What is the minimum rating (0-10)? "))
    except ValueError:
        print("Please enter a number between 0 and 10.")
        continue

    if 0 <= minimum_rating <= 10:
        break
    print("Please enter a rating between 0 and 10.")

matching_movies = [
    movie for movie in movies
    if movie["genre"].lower() in genres and movie["rating"] >= minimum_rating
]
matching_movies.sort(key=lambda movie: movie["rating"], reverse=True)

if not matching_movies:
    print("Sorry, no movies found in those genres.")
else:
    for number, movie in enumerate(matching_movies, start=1):
        print(f"{number}. {movie['title']} ({movie['year']}) - Rating: {movie['rating']}")
    print(f"Found {len(matching_movies)} movie(s) in the selected genres.")