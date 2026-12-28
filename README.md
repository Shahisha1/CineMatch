# CineMatch

### The "what should we watch?" helper.

Pick genres and a minimum rating in the terminal, or open the Streamlit app to search by title, narrow by year, sort results, and keep track of watched movies.

## Run the app

Install the requirements:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Then start Streamlit:

```bash
streamlit run ui.py
```

## Run the terminal version

```bash
python main.py
```

Enter genres separated by commas, then a minimum rating from 0 to 10.

## Saved preferences

The Streamlit app saves your selected genres and watched movies in `preferences.json` in the project folder. That file is ignored by Git, so it stays on your computer.

## Screenshots

Terminal version, running in Kitty:

![CineMatch in Kitty](screenshots/console-main.png)

Streamlit app:

![CineMatch Streamlit app](screenshots/streamlit-ui.png)
