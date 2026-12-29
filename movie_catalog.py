import json
import math
import os
from typing import TypedDict
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API_ROOT = "https://api.themoviedb.org/3"
TOKEN_ENV_VAR = "TMDB_READ_ACCESS_TOKEN"
MIN_VOTE_COUNT = 50


class TMDbError(Exception):
    pass


class Genre(TypedDict):
    id: int
    name: str


class Movie(TypedDict):
    id: int
    title: str
    year: int | None
    genre_ids: list[int]
    rating: float
    overview: str
    poster_path: str | None


def _api_get(endpoint: str, params: dict[str, str | int | float]) -> dict:
    token = os.environ.get(TOKEN_ENV_VAR, "").strip()
    if not token:
        raise TMDbError(
            f"Set the {TOKEN_ENV_VAR} environment variable to your TMDb Read Access Token."
        )

    url = f"{API_ROOT}/{endpoint}?{urlencode(params)}"
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
        },
    )

    try:
        with urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        if error.code == 401:
            message = "TMDb rejected the access token. Check TMDB_READ_ACCESS_TOKEN."
        elif error.code == 429:
            message = "TMDb rate limit reached. Wait a little and try again."
        else:
            message = f"TMDb returned HTTP {error.code}."
        raise TMDbError(message) from error
    except TimeoutError as error:
        raise TMDbError("The request to TMDb timed out. Try again.") from error
    except URLError as error:
        raise TMDbError(f"Could not connect to TMDb: {error.reason}") from error
    except json.JSONDecodeError as error:
        raise TMDbError("TMDb returned an invalid response.") from error

    if not isinstance(payload, dict):
        raise TMDbError("TMDb returned an invalid response.")
    return payload


def fetch_genres() -> list[Genre]:
    payload = _api_get("genre/movie/list", {"language": "en-US"})
    raw_genres = payload.get("genres")
    if not isinstance(raw_genres, list):
        raise TMDbError("TMDb returned an invalid genre list.")

    genres: list[Genre] = []
    for genre in raw_genres:
        if (
            not isinstance(genre, dict)
            or type(genre.get("id")) is not int
            or not isinstance(genre.get("name"), str)
        ):
            raise TMDbError("TMDb returned an invalid genre.")
        genres.append({"id": genre["id"], "name": genre["name"]})

    return sorted(genres, key=lambda genre: genre["name"].casefold())


def _normalize_movie(raw_movie: object) -> Movie:
    if not isinstance(raw_movie, dict):
        raise TMDbError("TMDb returned invalid movie data.")

    movie_id = raw_movie.get("id")
    title = raw_movie.get("title")
    raw_genre_ids = raw_movie.get("genre_ids", [])
    release_date = raw_movie.get("release_date", "")
    overview = raw_movie.get("overview", "")
    poster_path = raw_movie.get("poster_path")

    if type(movie_id) is not int or not isinstance(title, str):
        raise TMDbError("TMDb returned invalid movie data.")
    title = "".join(character for character in title if character.isprintable())
    if not isinstance(raw_genre_ids, list) or not all(
        type(genre_id) is int for genre_id in raw_genre_ids
    ):
        raise TMDbError("TMDb returned invalid movie genres.")
    if not isinstance(overview, str):
        overview = ""
    if poster_path is not None and not isinstance(poster_path, str):
        poster_path = None
    elif poster_path is not None and not poster_path.startswith("/"):
        poster_path = None

    try:
        rating = float(raw_movie.get("vote_average", 0))
    except (TypeError, ValueError) as error:
        raise TMDbError("TMDb returned an invalid movie rating.") from error
    if not math.isfinite(rating):
        raise TMDbError("TMDb returned an invalid movie rating.")

    year = None
    if isinstance(release_date, str) and len(release_date) >= 4:
        try:
            year = int(release_date[:4])
        except ValueError:
            pass

    return {
        "id": movie_id,
        "title": title,
        "year": year,
        "genre_ids": raw_genre_ids,
        "rating": rating,
        "overview": overview,
        "poster_path": poster_path,
    }


def fetch_movie_page(
    *,
    page: int,
    genre_ids: tuple[int, ...],
    year_start: int,
    year_end: int,
    minimum_rating: float,
    sort_order: str,
    title_query: str = "",
) -> tuple[list[Movie], int]:
    if page < 1 or page > 500:
        raise ValueError("TMDb page must be between 1 and 500.")

    if title_query.strip():
        endpoint = "search/movie"
        params: dict[str, str | int | float] = {
            "include_adult": "false",
            "language": "en-US",
            "page": page,
            "query": title_query.strip(),
        }
    else:
        endpoint = "discover/movie"
        params = {
            "include_adult": "false",
            "language": "en-US",
            "page": page,
            "primary_release_date.gte": f"{year_start}-01-01",
            "primary_release_date.lte": f"{year_end}-12-31",
            "sort_by": (
                "primary_release_date.desc"
                if sort_order == "Newest"
                else "vote_average.desc"
            ),
            "vote_average.gte": minimum_rating,
            "vote_count.gte": MIN_VOTE_COUNT,
        }
        if genre_ids:
            params["with_genres"] = "|".join(str(genre_id) for genre_id in genre_ids)

    payload = _api_get(endpoint, params)
    raw_movies = payload.get("results")
    total_pages = payload.get("total_pages")
    if (
        not isinstance(raw_movies, list)
        or type(total_pages) is not int
        or total_pages < 0
    ):
        raise TMDbError("TMDb returned an invalid movie list.")

    movies = [_normalize_movie(movie) for movie in raw_movies]
    matching_movies = [
        movie
        for movie in movies
        if year_start <= (movie["year"] or 0) <= year_end
        and movie["rating"] >= minimum_rating
        and (
            not genre_ids
            or bool(set(movie["genre_ids"]).intersection(genre_ids))
        )
    ]

    if sort_order == "Newest":
        matching_movies.sort(
            key=lambda movie: (movie["year"] or 0, movie["rating"]),
            reverse=True,
        )
    else:
        matching_movies.sort(
            key=lambda movie: (movie["rating"], movie["year"] or 0),
            reverse=True,
        )

    return matching_movies, min(total_pages, 500)
