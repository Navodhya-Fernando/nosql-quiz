import os
import random
from typing import List, Dict

import streamlit as st
from dotenv import load_dotenv
from pymongo import MongoClient

# ----------------------
# Config & Connections
# ----------------------
load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "nosql_quiz")

if not MONGO_URI:
    st.error("MONGO_URI not found. Please set it in a .env file.")
    st.stop()

@st.cache_resource
def get_db():
    client = MongoClient(MONGO_URI)
    return client[DB_NAME]

db = get_db()

st.set_page_config(page_title="NoSQL MCQ Practice", page_icon="🗃️", layout="wide")

# ----------------------
# Helper: list collections dynamically
# ----------------------
@st.cache_data(show_spinner=False)
def get_collection_names() -> list:
    cols = db.list_collection_names()
    cols = [c for c in cols if not c.startswith("system.") and c.strip()]
    try:
        cols.sort(key=lambda x: [int(tok) if tok.isdigit() else tok for tok in x.replace("_"," ").split()])
    except Exception:
        cols.sort()
    return cols

collections = get_collection_names()
if not collections:
    st.error("No collections found in this database. Check DB_NAME or import data.")
    st.stop()

# ----------------------
# UI Header
# ----------------------
st.title("🗃️ NoSQL MCQ Practice")
st.caption("Select a model paper (collection) and answer 40 questions. Your score will be calculated at the end.")

# ----------------------
# Sidebar Controls
# ----------------------
with st.sidebar:
    st.header("Settings")
    collection_name = st.selectbox("Choose a Collection (Paper)", collections, index=0)
    shuffle_qs = st.checkbox("Shuffle questions", value=True)
    shuffle_opts = st.checkbox("Shuffle options", value=True)
    st.markdown("---")
    st.markdown(f"**DB:** `{DB_NAME}`  •  **Collection:** `{collection_name}`")

# ----------------------
# Load Questions
# ----------------------
def fetch_questions(collection_name: str) -> List[Dict]:
    docs = list(db[collection_name].find({}, {"_id": 0}))
    return docs

@st.cache_data(show_spinner=False)
def load_questions_for_collection(col_name: str, shuffle_questions: bool, shuffle_options: bool) -> List[Dict]:
    questions = fetch_questions(col_name)
    if not questions:
        return []
    if shuffle_questions:
        random.Random(42).shuffle(questions)
    if shuffle_options:
        for q in questions:
            if isinstance(q.get("options"), list):
                random.Random(123).shuffle(q["options"])
    return questions

questions = load_questions_for_collection(collection_name, shuffle_qs, shuffle_opts)

if not questions:
    st.warning("No questions found in this collection. Please ensure it has documents.")
    st.stop()

questions = questions[:40]

# ----------------------
# State Management
# ----------------------
# Track which collection is active and whether the user submitted
if "submitted" not in st.session_state or st.session_state.get("active_collection") != collection_name:
    st.session_state.submitted = False
    st.session_state.active_collection = collection_name

# ----------------------
# Render Questions
# ----------------------
for idx, q in enumerate(questions, start=1):
    with st.container(border=True):
        st.markdown(f"**Q{idx}. {q.get('question','')}**")
        opts = q.get("options", [])
        key = f"q_{idx}"
        st.radio(
            "Your answer:",
            options=opts,
            key=key,
            index=None,
            horizontal=False,
            label_visibility="collapsed",
        )
        meta = f"*Topic:* `{q.get('topic','')}`  •  *Difficulty:* `{q.get('difficulty','')}`"
        st.caption(meta)

        # If submitted, show per-question feedback inline
        if st.session_state.get("submitted", False):
            selected = st.session_state.get(key)
            correct_ans = q.get("answer")
            if selected is None:
                st.info("📌 No answer selected for this question.")
            elif selected == correct_ans:
                st.success("✅ Correct")
            else:
                st.error(f"❌ Incorrect. **Correct answer:** {correct_ans}")

st.markdown("---")

# ----------------------
# Submit & Score
# ----------------------
col1, col2, col3 = st.columns([1,1,2])
with col1:
    if st.button("Submit Answers", type="primary", disabled=st.session_state.get("submitted", False)):
        st.session_state.submitted = True
with col2:
    if st.button("Reset Paper"):
        # Clear only the q_* keys for answers and reset submitted state
        keys_to_clear = [k for k in st.session_state.keys() if k.startswith("q_")]
        for k in keys_to_clear:
            del st.session_state[k]
        st.session_state.submitted = False
        st.experimental_rerun()

# After submission, compute score
if st.session_state.get("submitted", False):
    total = len(questions)
    correct = 0
    details = []

    for idx, q in enumerate(questions, start=1):
        key = f"q_{idx}"
        selected = st.session_state.get(key)
        ans = q.get("answer")
        is_correct = (selected == ans)
        if is_correct:
            correct += 1
        details.append((idx, selected, ans, is_correct, q.get("topic",""), q.get("difficulty","")))

    st.success(f"✅ You scored **{correct} / {total}**")
    st.progress(correct/total if total else 0.0)

    with st.expander("See detailed results"):
        for (idx, selected, ans, is_correct, topic, diff) in details:
            icon = "🟢" if is_correct else "🔴"
            st.markdown(f"{icon} **Q{idx}** &nbsp; | &nbsp; *Topic:* `{topic}` • *Difficulty:* `{diff}`")
            st.markdown(f"- Your answer: {selected if selected is not None else '—'}")
            st.markdown(f"- Correct answer: **{ans}**")
            st.markdown("---")

st.caption("© 2025 NoSQL MCQ Practice — built with Streamlit & MongoDB")