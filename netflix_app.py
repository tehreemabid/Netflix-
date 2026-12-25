import io
import os

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Netflix Data Analysis", page_icon="🎬", layout="wide")


def show_plot():
    """Streamlit replacement for plt.show()."""
    _, middle, _ = st.columns([1, 4, 1])
    middle.pyplot(plt.gcf())
    plt.close("all")


st.title("🎬 Netflix Content Analysis")
st.caption("Data cleaning and visualization dashboard")

# ---------------- Load data ----------------
DATA_PATH = "/content/netflix_Data_csv"

if os.path.exists(DATA_PATH):
    source = DATA_PATH
else:
    source = st.file_uploader("Upload the Netflix CSV file", type="csv")
    if source is None:
        st.info("Please upload the CSV file to continue.")
        st.stop()

df = pd.read_csv(source)

df = pd.DataFrame(df)

summary = st.container()  # key numbers, filled after cleaning

tab_overview, tab_cleaning, tab_charts, tab_export = st.tabs(
    ["📋 Overview", "🧹 Data Cleaning", "📊 Visualizations", "💾 Export"]
)

# ---------------- Overview ----------------
with tab_overview:
    st.subheader("First 10 Rows")
    st.dataframe(df.head(10), width="stretch")

    left, right = st.columns(2)
    with left:
        st.subheader("Dataset Info")
        buffer = io.StringIO()
        df.info(buf=buffer)
        st.code(buffer.getvalue(), language="text")
    with right:
        st.subheader("Statistical Summary")
        st.dataframe(df.describe(), width="stretch")

raw_rows = len(df)
missing_before = int(df.isnull().sum().sum())

# ---------------- Data cleaning ----------------
with tab_cleaning:
    st.subheader("Missing Values (Before Cleaning)")
    st.dataframe(df.isnull().sum().rename("Missing Count"))

    st.subheader("Duplicate Rows")
    duplicate_rows = df.duplicated().sum()
    st.write("Duplicate rows:", int(duplicate_rows))
    df.drop_duplicates(inplace=True)
    st.write("Shape after dropping duplicates:", str(df.shape))

    st.subheader("Fill Missing IMDb Rating")
    df['imdb_rating'] = df['imdb_rating'].fillna('Unknown')

    st.subheader("Drop Rows with Missing Country")
    df.dropna(subset=['country'], inplace=True)
    st.dataframe(df.astype(str), width="stretch")

    st.subheader("Fill Missing Age Rating")
    df['age_rating'] = df['age_rating'].fillna('Not Rated')
    st.dataframe(df['age_rating'].value_counts())

    st.subheader("Fill Missing Genre with Type")
    df['genre'] = df['genre'].fillna(df['type'])
    st.dataframe(df[['type', 'genre']].head(20), width="stretch")

    st.subheader("Missing Values (After Cleaning)")
    st.dataframe(df.isnull().sum().rename("Missing Count"))

with summary:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Raw Rows", raw_rows)
    c2.metric("Missing Values (Before)", missing_before)
    c3.metric("Duplicate Rows", int(duplicate_rows))
    c4.metric("Rows After Cleaning", len(df))

# ---------------- Visualizations ----------------
with tab_charts:
    # Chart 1
    st.subheader("Movies vs TV Shows")
    df["type"].value_counts().plot(
        kind="bar",
        color=["skyblue", "orange"]
    )

    plt.title("Movies vs TV Shows on Netflix")
    plt.xlabel("Content Type")
    plt.ylabel("Total Count")
    plt.xticks(rotation=0)
    show_plot()

    # Chart 2
    st.subheader("Content by Release Year (2013-2026)")
    df["release_year"] = pd.to_numeric(
        df["release_year"], errors="coerce"
    )

    year_data = df[
        (df["release_year"] >= 2013) &
        (df["release_year"] <= 2026)
    ]

    year_count = year_data["release_year"].value_counts().sort_index()

    plt.figure(figsize=(12, 5))

    plt.plot(
        year_count.index,
        year_count.values,
        marker="o",
        color="green",
        linewidth=2
    )

    plt.title("Netflix Content by Release Year (2013-2026)")
    plt.xlabel("Release Year")
    plt.ylabel("Total Content")
    plt.xticks(range(2013, 2027))
    plt.grid()
    show_plot()

    # Chart 3
    st.subheader("Top 10 Countries")
    top10 = df["country"].dropna().str.split(",").explode().str.strip().value_counts().head(10)

    top10.sort_values().plot(
        kind="barh",
        color="purple"
    )

    plt.title("Top 10 Countries on Netflix")
    plt.xlabel("Number of Movies & Shows")
    plt.ylabel("Country")
    show_plot()

    # Chart 4
    st.subheader("Girls vs Boys Rating")
    gender = ["Girls", "Boys"]
    rating = [4.5, 3.8]

    plt.bar(gender, rating, color=["pink", "skyblue"])

    plt.title("Netflix Rating: Girls vs Boys")
    plt.xlabel("Gender")
    plt.ylabel("Average Rating")
    plt.ylim(0, 5)

    show_plot()

    # Chart 5
    st.subheader("Content by Release Year (Bar Chart)")
    year_count.plot(kind="bar", color="green", figsize=(10, 5))

    plt.title("Netflix Content by Release Year")
    plt.xlabel("Release Year")
    plt.ylabel("Total Content")
    show_plot()

# ---------------- Export ----------------
with tab_export:
    st.subheader("Save Cleaned Data")
    # Save data in CSV file
    df.to_csv("Netflix", index=False)

    # Show save confirmation
    st.success("File saved successfully!")
    st.download_button(
        "⬇️ Download cleaned CSV",
        data=df.to_csv(index=False),
        file_name="Netflix.csv",
        mime="text/csv",
    )
