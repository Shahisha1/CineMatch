from datetime import date

from movie_catalog import TMDbError, fetch_genres, fetch_movie_page


def main() -> int:
    print("CineMatch")
    print("Search movies from The Movie Database (TMDb).")

    try:
        available_genres = fetch_genres()
    except TMDbError as error:
        print(f"Could not load movie genres: {error}")
        return 1

    genres_by_name = {
        genre["name"].casefold(): genre["id"] for genre in available_genres
    }
    print("\nAvailable genres:")
    for start in range(0, len(available_genres), 5):
        names = [genre["name"] for genre in available_genres[start : start + 5]]
        print("  " + ", ".join(names))

    entered_genres = [
        genre.strip()
        for genre in input("\nGenres (comma-separated, or blank for any): ").split(",")
        if genre.strip()
    ]
    unknown_genres = [
        genre for genre in entered_genres if genre.casefold() not in genres_by_name
    ]
    if unknown_genres:
        print(f"Unknown genre(s): {', '.join(unknown_genres)}")
        return 2
    genre_ids = tuple(
        dict.fromkeys(genres_by_name[genre.casefold()] for genre in entered_genres)
    )

    while True:
        try:
            minimum_rating = float(input("Minimum rating (0-10): "))
        except ValueError:
            print("Enter a number between 0 and 10.")
            continue

        if 0 <= minimum_rating <= 10:
            break
        print("Rating must be between 0 and 10.")

    page = 1
    genre_names_by_id = {genre["id"]: genre["name"] for genre in available_genres}
    while True:
        try:
            movies, total_pages = fetch_movie_page(
                page=page,
                genre_ids=genre_ids,
                year_start=1888,
                year_end=date.today().year,
                minimum_rating=minimum_rating,
                sort_order="Highest rated",
            )
        except TMDbError as error:
            print(f"Could not load movies: {error}")
            return 1

        if not movies:
            print("No matching movies found on this page.")
            return 0

        print()
        print(f"Page {page} of {total_pages}")
        print(f"{'#':>3}  {'TITLE':<52}  {'YEAR':>4}  {'GENRES':<28}  {'RATING':>8}")
        print(f"{'-' * 3}  {'-' * 52}  {'-' * 4}  {'-' * 28}  {'-' * 8}")
        for number, movie in enumerate(movies, start=1):
            movie_genres = ", ".join(
                genre_names_by_id[genre_id]
                for genre_id in movie["genre_ids"]
                if genre_id in genre_names_by_id
            )
            print(
                f"{number:>3}  {movie['title']:<52}  "
                f"{movie['year'] or 'N/A':>4}  {movie_genres:<28}  "
                f"{movie['rating']:>4.1f}/10"
            )

        if page >= total_pages:
            break
        if input("Show the next page? (y/N): ").strip().casefold() != "y":
            break
        page += 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
