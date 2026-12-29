# CineMatch

Movie information and genre lists are fetched from TMDb, so you don't have to add each movie yourself. The terminal version filters by genre and rating; the Streamlit app also searches by title, filters by year, sorts results, and keeps a watched list.

Requires Python 3.10 or newer.

## Set up TMDb access

Create an API Read Access Token in your [TMDb API settings](https://www.themoviedb.org/settings/api). Set it in the terminal before starting either version.

On macOS or Linux:

```bash
export TMDB_READ_ACCESS_TOKEN="your-read-access-token"
```

On Windows PowerShell:

```powershell
$env:TMDB_READ_ACCESS_TOKEN = "your-read-access-token"
```

Keep the token private. Do not put it in the source files or commit it to Git.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate`.

## Run the Streamlit app

```bash
streamlit run ui.py
```

The app opens in your browser. Choose genres and filters in the sidebar; results come from TMDb.

## Run the terminal version

```bash
python main.py
```

Enter genres separated by commas and a minimum rating. The terminal version can show additional result pages.

## Saved preferences

The Streamlit app saves selected genres and watched movies in `preferences.json` in the project folder. That file is ignored by Git and stays on your computer.

## Screenshots

Terminal version, running in Kitty:

![CineMatch in Kitty](screenshots/console-main.png)

Streamlit app:

![CineMatch Streamlit app](screenshots/streamlit-ui.png)

This product uses the TMDB API but is not endorsed or certified by TMDB.
