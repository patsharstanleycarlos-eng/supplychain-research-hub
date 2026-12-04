import streamlit as st
import sqlite3
import pandas as pd
import uuid
from contextlib import closing
from datetime import date
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

# APPLICATION CONFIGURATION

st.set_page_config(
    page_title="SupplyChain Research Hub",
    page_icon="📚",
    layout="wide"
)
# PROFESSIONAL APPLICATION DESIGN

st.markdown("""
<style>

/* MAIN BACKGROUND */

.stApp {
    background-color: #F4F7FB;
    color: #172B4D;
}

/* REMOVE TOP DECORATION */

header {
    background: transparent;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #102A43,
        #173F5F
    );
}

[data-testid="stSidebar"] * {
    color: white !important;
}

/* HEADINGS */

h1, h2, h3 {
    color: #102A43;
    font-weight: 750;
}

/* BUTTONS */

.stButton > button {
    background: #0D9488;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
    font-weight: bold;
    transition: 0.3s;
}

.stButton > button:hover {
    background: #0F766E;
    color: white;
    transform: translateY(-2px);
}

/* INPUT FIELDS */

.stTextInput input,
.stTextArea textarea {
    border-radius: 10px;
    border: 1px solid #D9E2EC;
}

/* DATAFRAMES */

[data-testid="stDataFrame"] {
    border-radius: 12px;
}

/* METRIC CARDS */

[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 15px;
    border-left: 5px solid #0D9488;
    box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

/* CONTENT WIDTH */

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

</style>
""", unsafe_allow_html=True)

# CREATE FOLDERS

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
PAPER_DIR = BASE_DIR / "research_papers"

DATABASE_DIR.mkdir(parents=True, exist_ok=True)
PAPER_DIR.mkdir(parents=True, exist_ok=True)

# DATABASE CONNECTION

def connect_db():
    return sqlite3.connect(
        DATABASE_DIR / "research.db"
    )

# CREATE DATABASE TABLE

def create_database():

    with closing(connect_db()) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS papers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    author TEXT,
                    year INTEGER,
                    category TEXT,
                    keywords TEXT,
                    abstract TEXT,
                    filename TEXT,
                    extracted_text TEXT
                )
            """)


create_database()

# APPLICATION TITLE

st.markdown("""
<div style="
    background: linear-gradient(
        120deg,
        #102A43,
        #0D9488
    );
    padding: 40px;
    border-radius: 20px;
    color: white;
    margin-bottom: 30px;
">

<h1 style="color:white; font-size:36px;">
📚 SupplyChain Research Hub
</h1>

<h3 style="color:#D9F3F0;">
Discover. Research. Analyse. Innovate.
</h3>

<p style="font-size:17px; color:white;">
Your gateway to academic research in
Procurement, Logistics and Transportation.
</p>

</div>
""", unsafe_allow_html=True)

# NAVIGATION

menu = st.sidebar.selectbox(
    "Navigation",
    [
        "Home Dashboard",
        "Procurement",
        "Logistics",
        "Transportation",
        "Upload Research",
        "Search Research"
    ]
)

# GET RESEARCH DATA

@st.cache_data(ttl="30s")
def get_papers(include_extracted_text=False):
    columns = (
        "id, title, author, year, category, keywords, abstract, filename, extracted_text"
        if include_extracted_text
        else "id, title, author, year, category, keywords"
    )

    with closing(connect_db()) as conn:
        return pd.read_sql_query(
            f"SELECT {columns} FROM papers ORDER BY id DESC",
            conn
        )


# HOME DASHBOARD

if menu == "Home Dashboard":

    st.subheader("Explore Research Categories")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div style="background:white;padding:25px;border-radius:15px;border-top:5px solid #0D9488;min-height:190px;">
        <h2>🛒</h2><h3>Procurement</h3>
        <p>Discover research on supplier management, strategic sourcing and purchasing.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div style="background:white;padding:25px;border-radius:15px;border-top:5px solid #2563EB;min-height:190px;">
        <h2>📦</h2><h3>Logistics</h3>
        <p>Explore inventory management, warehousing and distribution research.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div style="background:white;padding:25px;border-radius:15px;border-top:5px solid #F59E0B;min-height:190px;">
        <h2>🚚</h2><h3>Transportation</h3>
        <p>Explore freight management, fleet operations and transport systems.</p>
        </div>
        """, unsafe_allow_html=True)

    df = get_papers()
    total = len(df)

    if total > 0:
        chart = df["category"].value_counts()
        st.bar_chart(
            chart,
            alt="Number of research papers by supply chain category"
        )

        st.subheader("Recently Added Research")
        st.dataframe(
            df[["title", "author", "year", "category"]],
            hide_index=True,
            alt="Recently added supply chain research papers"
        )
    else:
        st.info("No research papers uploaded yet.")


# CATEGORY PAGES

elif menu in [
    "Procurement",
    "Logistics",
    "Transportation"
]:

    st.header(menu + " Research")

    df = get_papers(include_extracted_text=True)

    category_df = df[
        df["category"] == menu
    ]

    st.write(
        f"Available research papers: {len(category_df)}"
    )

    st.dataframe(
        category_df[[
            "title",
            "author",
            "year",
            "keywords"
        ]],
        hide_index=True,
        alt=f"{menu} research papers"
    )


# UPLOAD RESEARCH PAPERS

elif menu == "Upload Research":

    st.header("Upload Academic Research")

    with st.form("upload_form"):

        title = st.text_input(
            "Research Paper Title"
        )

        author = st.text_input(
            "Author Name"
        )

        year = st.number_input(
            "Publication Year",
            min_value=1900,
            max_value=2100,
            value=date.today().year
        )

        category = st.selectbox(
            "Research Category",
            [
                "Procurement",
                "Logistics",
                "Transportation"
            ]
        )

        keywords = st.text_input(
            "Research Keywords"
        )

        abstract = st.text_area(
            "Research Abstract"
        )

        uploaded_file = st.file_uploader(
            "Upload Research PDF",
            type=["pdf"]
        )

        submitted = st.form_submit_button(
            "Upload Research"
        )

    if submitted:

        if title.strip() and author.strip() and uploaded_file:

            if uploaded_file.size > 10 * 1024 * 1024:

                st.error("PDF must be smaller than 10 MB.")

            else:

                try:

                    reader = PdfReader(uploaded_file)

                    if reader.is_encrypted:

                        st.error(
                            "Please upload an unlocked PDF."
                        )

                    else:

                        text = "\n".join(
                            page.extract_text() or ""
                            for page in reader.pages
                        )

                        filename = (
                            str(uuid.uuid4()) + ".pdf"
                        )

                        filepath = PAPER_DIR / filename

                        with filepath.open("wb") as f:
                            f.write(uploaded_file.getvalue())

                        try:
                            with closing(connect_db()) as conn:
                                with conn:
                                    conn.execute("""
                                        INSERT INTO papers
                                        (
                                            title,
                                            author,
                                            year,
                                            category,
                                            keywords,
                                            abstract,
                                            filename,
                                            extracted_text
                                        )
                                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                                    """, (
                                        title.strip(),
                                        author.strip(),
                                        int(year),
                                        category,
                                        keywords.strip(),
                                        abstract.strip(),
                                        filename,
                                        text
                                    ))
                        except sqlite3.Error:
                            filepath.unlink(missing_ok=True)
                            raise

                        get_papers.clear()

                        st.success(
                            "Research paper uploaded successfully!"
                        )

                except (PdfReadError, OSError, sqlite3.Error) as e:
                    st.error(f"Upload failed: {e}")

        else:

            st.warning(
                "Please enter the title, author and PDF."
            )


# SEARCH RESEARCH PAPERS

elif menu == "Search Research":

    st.header("Search Research Library")

    search = st.text_input(
        "Enter title, author, keyword or research topic"
    ).strip()

    if search:

        df = get_papers()

        mask = df[
            [
                "title",
                "author",
                "keywords",
                "abstract",
                "extracted_text"
            ]
        ].fillna("").astype(str).apply(
            lambda column: column.str.contains(
                search,
                case=False,
                regex=False
            )
        ).any(axis=1)

        results = df[mask]

        st.write(
            f"Search results: {len(results)}"
        )

        for _, row in results.iterrows():

            with st.expander(row["title"]):

                st.write("Author:", row["author"])

                st.write("Year:", row["year"])

                st.write(
                    "Category:",
                    row["category"]
                )

                st.write(
                    "Abstract:",
                    row["abstract"]
                )

                filepath = PAPER_DIR / str(row["filename"])

                if filepath.is_file():
                    with filepath.open("rb") as f:
                        st.download_button(
                            "Download Research PDF",
                            data=f.read(),
                            file_name=str(row["title"]).replace("/", "-").replace("\\", "-") + ".pdf",
                            key=f"download_{row['id']}",
                            width="stretch"
                        )

st.sidebar.markdown("---")

st.sidebar.write(
    "SupplyChain Research Hub | Student Edition"
)