"""Netflix Analyzing - Streamlit + Plotly dashboard."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DATA_FILE = Path(__file__).with_name("Netflix_Cleaned.csv")
RED = "#E50914"
CARD = "#181818"
MUTED = "#A3A3A3"
PALETTE = [RED, "#FF7A00", "#FFC300", "#2EC4B6", "#3A86FF",
           "#8338EC", "#FF4D8D", "#70C100", "#00B4D8", "#FF6B6B"]
CHART_HEIGHT = 400

st.set_page_config(page_title="Netflix Analyzing", page_icon="🎬",
                   layout="wide", initial_sidebar_state="auto")


# ---------------------------------------------------------------- data
@st.cache_data
def load_data(path: str, modified: float) -> pd.DataFrame:
    df = pd.read_csv(path)
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].str.strip()

    df["country"] = df["country"].replace({
        "USA": "United States", "U.S.A": "United States",
        "U.K.": "United Kingdom", "Indai": "India",
        "South Krea": "South Korea"})
    df["age_rating"] = df["age_rating"].replace(
        {"TV 14": "TV-14", "U A 13+": "U/A 13+"})
    df.loc[df["platform"].str.lower() == "netflix", "platform"] = "Netflix"
    df["imdb_rating"] = pd.to_numeric(df["imdb_rating"], errors="coerce")
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce").astype("Int64")

    # Multi-value fields become lists, e.g. "Crime / Drama" -> two genres.
    def split(text):
        return [p.strip() for p in str(text).split("/") if p.strip()]

    fixes = {"sci fi": "Sci-Fi", "sci-fi": "Sci-Fi"}
    placeholders = {"tv show", "movie"}  # not real genres
    df["genres"] = df["genre"].apply(lambda g: [
        fixes.get(p.lower(), p.title()) for p in split(g)
        if p.lower() not in placeholders])
    df["countries"] = df["country"].apply(split)
    return df


# ---------------------------------------------------------------- style
st.markdown(f"""
<style>
.stApp {{background:#000;}}
header[data-testid="stHeader"] {{background:transparent;}}
.block-container {{padding:2.5rem 2rem 3rem; max-width:1400px;}}
section[data-testid="stSidebar"] {{background:#0B0B0B; border-right:1px solid #222;}}
.brand {{color:{RED}; font-size:1.7rem; font-weight:900; letter-spacing:3px;}}
.side-label {{color:{MUTED}; font-size:.75rem; letter-spacing:2px; margin:1rem 0 .4rem;}}
.nav a {{display:block; padding:.5rem .8rem; border-radius:8px; color:#fff !important;
        text-decoration:none !important; border-left:3px solid transparent; font-weight:500;}}
.nav a:hover {{background:#1f1f1f; border-left-color:{RED};}}
.title {{color:{RED}; font-size:clamp(2rem,5vw,3.4rem); font-weight:900;
        letter-spacing:4px; line-height:1.1; margin:0;}}
.subtitle {{color:{MUTED}; margin:.4rem 0 1.5rem;}}
.grid {{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:1rem; margin-bottom:1rem;}}
.card {{background:{CARD}; border:1px solid #262626; border-radius:16px; padding:1.4rem 1.5rem;
       display:flex; align-items:center; gap:1.2rem; min-height:140px; transition:.2s;}}
.card:hover {{border-color:{RED}; transform:translateY(-3px);}}
.card svg {{width:46px; height:46px; flex:none; stroke:{RED}; fill:none; stroke-width:1.8;
           stroke-linecap:round; stroke-linejoin:round;}}
.value {{font-size:2.6rem; font-weight:800; line-height:1; color:#fff;}}
.name {{font-weight:600; margin-top:.35rem; color:#fff;}}
.note {{color:{MUTED}; font-size:.8rem;}}
[class*="st-key-chart_"] {{background:{CARD}; border:1px solid #262626; border-radius:16px; padding:1rem;}}
.anchor {{scroll-margin-top:4rem;}}
@media (max-width:640px) {{
  .block-container {{padding:3rem .8rem;}}
  .card {{flex-direction:column; align-items:flex-start; gap:.6rem; padding:1rem;}}
  .value {{font-size:2rem;}}
}}
</style>""", unsafe_allow_html=True)

ICONS = {
    "movie": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4"/>',
    "tv": '<rect x="2" y="7" width="20" height="13" rx="2"/><path d="M8 2l4 5 4-5"/>',
    "content": '<path d="M12 3l9 5-9 5-9-5 9-5zM3 13l9 5 9-5M3 17l9 5 9-5"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
}


def metric_card(icon, value, name, note):
    return (f'<div class="card"><svg viewBox="0 0 24 24">{ICONS[icon]}</svg><div>'
            f'<div class="value">{value:,}</div><div class="name">{name}</div>'
            f'<div class="note">{note}</div></div></div>')


def show(fig, key, title, height=CHART_HEIGHT):
    fig.update_layout(
        title=dict(text=title, x=0.01, font=dict(size=17, color="#fff")),
        height=height, margin=dict(l=10, r=30, t=60, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E5E5E5"),
        hoverlabel=dict(bgcolor="#000", bordercolor=RED, font_color="#fff"))
    fig.update_xaxes(gridcolor="#2A2A2A", zeroline=False, title=None, automargin=True)
    fig.update_yaxes(gridcolor="#2A2A2A", zeroline=False, title=None, automargin=True)
    with st.container(key=f"chart_{key}"):
        st.plotly_chart(fig, theme=None, key=key, config={"displayModeBar": False})


def ranked_bar(series, key, title):
    data = series.value_counts().rename_axis("label").reset_index(name="count")
    data = data.sort_values(["count", "label"], ascending=[False, True]).head(10)
    fig = px.bar(data, x="count", y="label", orientation="h", text="count",
                 color="label", color_discrete_sequence=PALETTE)
    fig.update_traces(textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}: %{x} titles<extra></extra>")
    fig.update_layout(showlegend=False)
    fig.update_yaxes(categoryorder="array", categoryarray=data["label"][::-1].tolist(),
                     showgrid=False)
    show(fig, key, title)


def anchor(name):
    st.markdown(f'<div class="anchor" id="{name}"></div>', unsafe_allow_html=True)


if not DATA_FILE.exists():
    st.error(f"Dataset not found. Put {DATA_FILE.name} in the same folder as app.py.")
    st.stop()
df = load_data(str(DATA_FILE), DATA_FILE.stat().st_mtime)

# ---------------------------------------------------------------- sidebar
years = df["release_year"].dropna()
first_year, last_year = int(years.min()), int(years.max())


def reset_filters():
    for key in ("f_type", "f_platform", "f_country", "f_genre", "f_rating", "f_year"):
        st.session_state.pop(key, None)


with st.sidebar:
    st.markdown('<div class="brand">NETFLIX</div>', unsafe_allow_html=True)
    st.markdown('<div class="side-label">NAVIGATION</div><div class="nav">' + "".join(
        f'<a href="#{i}" target="_self">{label}</a>' for i, label in [
            ("overview", "📊 Overview"), ("content", "🎬 Movies and Genres"),
            ("countries", "🌍 Countries and Years"), ("ratings", "⭐ Ratings"),
            ("data", "🗂️ Data")]) + "</div>", unsafe_allow_html=True)
    st.markdown('<div class="side-label">FILTERS</div>', unsafe_allow_html=True)
    f_type = st.multiselect("Type", sorted(df["type"].unique()), key="f_type", placeholder="All types")
    f_platform = st.multiselect("Platform", sorted(df["platform"].unique()), key="f_platform",
                                placeholder="All platforms")
    f_country = st.multiselect("Country", sorted({c for x in df["countries"] for c in x}),
                               key="f_country", placeholder="All countries")
    f_genre = st.multiselect("Genre", sorted({g for x in df["genres"] for g in x}),
                             key="f_genre", placeholder="All genres")
    f_rating = st.multiselect("Age rating", sorted(df["age_rating"].unique()),
                              key="f_rating", placeholder="All ratings")
    f_year = st.slider("Release year", first_year, last_year, (first_year, last_year), key="f_year")
    st.button("Reset filters", on_click=reset_filters, width="stretch")

view = df
for column, chosen in (("type", f_type), ("platform", f_platform), ("age_rating", f_rating)):
    if chosen:
        view = view[view[column].isin(chosen)]
for column, chosen in (("countries", f_country), ("genres", f_genre)):
    if chosen:
        view = view[view[column].apply(lambda values: bool(set(values) & set(chosen)))]
if f_year != (first_year, last_year):  # full range keeps rows with no year
    view = view[view["release_year"].between(*f_year).fillna(False)]

# ---------------------------------------------------------------- page
anchor("overview")
st.markdown('<div class="title">NETFLIX ANALYZING</div>'
            f'<div class="subtitle">Showing {len(view):,} of {len(df):,} records</div>',
            unsafe_allow_html=True)

movies = int((view["type"] == "Movie").sum())
shows = int((view["type"] == "TV Show").sum())
country_count = view["countries"].explode().nunique()
share = lambda n: f"{n / len(view):.1%} of selected content" if len(view) else "No matching content"
st.markdown('<div class="grid">'
            + metric_card("movie", movies, "Total Movies", share(movies))
            + metric_card("tv", shows, "Total TV Shows", share(shows))
            + metric_card("content", len(view), "Total Content", "Movies and TV shows")
            + metric_card("globe", country_count, "Total Countries", "Producing countries")
            + "</div>", unsafe_allow_html=True)

if view.empty:
    st.warning("No titles match these filters. Change or reset them in the sidebar.")
    st.stop()

anchor("content")
left, right = st.columns(2)
with left:
    types = view["type"].value_counts()
    fig = go.Figure(go.Pie(
        labels=types.index, values=types.values, hole=0.65, textinfo="percent",
        marker=dict(colors=[RED if t == "TV Show" else "#3A86FF" for t in types.index],
                    line=dict(color=CARD, width=3)),
        hovertemplate="%{label}: %{value} (%{percent})<extra></extra>"))
    fig.add_annotation(text=f"<b>{len(view):,}</b><br>titles", showarrow=False, font=dict(size=22))
    fig.update_layout(legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.02))
    show(fig, "types", "Movies vs TV Shows")
with right:
    ranked_bar(view["genres"].explode().dropna(), "genres", "Top 10 Genres")

anchor("countries")
left, right = st.columns(2)
with left:
    ranked_bar(view["countries"].explode().dropna(), "countries", "Top 10 Countries")
with right:
    per_year = (view.dropna(subset=["release_year"])
                .groupby(["release_year", "type"]).size().reset_index(name="count"))
    fig = px.bar(per_year, x="release_year", y="count", color="type",
                 color_discrete_map={"TV Show": RED, "Movie": "#3A86FF"})
    fig.update_traces(hovertemplate="%{x}: %{y}<extra>%{fullData.name}</extra>")
    fig.update_layout(legend=dict(orientation="h", title=None, x=1, xanchor="right", y=1.08))
    show(fig, "years", "Content by Release Year")

anchor("ratings")
st.subheader("Ratings Analysis")
left, right = st.columns(2)
with left:
    ages = view["age_rating"].value_counts().rename_axis("rating").reset_index(name="count")
    fig = px.bar(ages, x="rating", y="count", text="count", color="rating",
                 color_discrete_sequence=PALETTE)
    fig.update_traces(textposition="outside", cliponaxis=False,
                      hovertemplate="%{x}: %{y} titles<extra></extra>")
    fig.update_layout(showlegend=False)
    show(fig, "ages", "Age Ratings")
with right:
    scores = view["imdb_rating"].dropna()
    fig = go.Figure(go.Histogram(
        x=scores, xbins=dict(start=5, end=10, size=0.5), marker_color="#FFC300",
        marker_line=dict(color=CARD, width=2),
        hovertemplate="IMDb %{x}: %{y} titles<extra></extra>"))
    average = f" (average {scores.mean():.2f})" if len(scores) else ""
    show(fig, "imdb", "IMDb Scores" + average)

anchor("data")
with st.expander("View and download filtered data"):
    table = view.drop(columns=["genres", "countries"])
    st.dataframe(table, hide_index=True, width="stretch")
    st.download_button("Download CSV", table.to_csv(index=False).encode("utf-8"),
                       "netflix_filtered.csv", "text/csv")
