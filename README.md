# Netflix Analyzing

A dark, Netflix-style analytics dashboard built with Streamlit, pandas and Plotly.

## Run it

Requires a recent Python 3.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501.

## Files

| File | Purpose |
|---|---|
| `app.py` | The dashboard |
| `requirements.txt` | Python packages |
| `Netflix_Cleaned.csv` | Your data (keep it beside `app.py`) |
| `.streamlit/config.toml` | Black and red theme |

`.streamlit` is a hidden folder on macOS and Linux. Keep it when copying the project.

## How the numbers are calculated

The app tidies the data in memory. The CSV file is not changed.

- Spaces are trimmed; country, platform and age-rating variants are merged (`Indai` to India, `South Krea` to South Korea, `TV 14` to TV-14).
- Values with `/` are split, so `Crime / Drama` counts once under each genre, and `Sweden / Denmark` under each country.
- `TV Show` and `Movie` in the genre column are placeholders and are left out of genre charts.
- Missing release years and non-numeric IMDb scores are left out of those charts only.
- **Total Content** counts rows, not unique titles. Some titles appear more than once.
- All platforms in the file are included. Pick *Netflix* in the Platform filter for Netflix only.

## Things to check in the source data

- Many titles are repeated, sometimes as both Movie and TV Show.
- Some TV shows have a movie-style duration (for example Breaking Bad, "Movie: 105 min").
- Some countries look wrong (for example *Elite* is listed as `U.K.`).

The app reports what the file says. Correct these in the CSV if they matter for your work.
