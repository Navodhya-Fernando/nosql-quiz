# NoSQL MCQ Practice App 🗃️

Interactive **Streamlit-based** quiz platform for practicing NoSQL and MongoDB MCQs, with real-time scoring and per-question feedback.

[![Platform](https://img.shields.io/badge/Platform-Web%20%7C%20Streamlit-blue)](#)  
[![Language](https://img.shields.io/badge/Language-Python%203.10+-yellow)](#)  
[![Database](https://img.shields.io/badge/Database-MongoDB%20Atlas-green)](#)  
[![License](https://img.shields.io/badge/License-MIT-red)](#)  
[![Version](https://img.shields.io/badge/Version-1.0.0-orange)](#)

---

## Live App

[**🔗 Try the App Here**](https://nosql-quiz.streamlit.app)

---

## Features

- **Multiple Model Papers:** Practice 6 sets of 40 MCQs each.  
- **Dynamic Question Loading:** Fetches questions from MongoDB Atlas.  
- **Per-Question Feedback:** See correct answers after submission.  
- **Score Summary:** Instant scoring with detailed breakdown.  
- **Shuffle Options:** Randomize questions and answer order.

---

## Installation

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup MongoDB
- Create a free **MongoDB Atlas** cluster.  
- Add your connection URI and DB name to `.streamlit/secrets.toml`:
```toml
MONGO_URI = "your-mongodb-uri"
DB_NAME = "Questions"
```

---

## Usage

Run the app locally:
```bash
streamlit run app.py
```

Open the browser at the URL provided by Streamlit (default: `http://localhost:8501`).

---

## Project Structure

```
nosql-mcq-practice/
├─ app.py                     # Main Streamlit app  
├─ requirements.txt           # Python dependencies  
├─ .streamlit/
│  └─ secrets.toml            # MongoDB credentials (not in git)  
├─ README.md                  # This file  
└─ .gitignore                 # Ignore secrets, caches, etc.  
```

---

## Roadmap

- Add per-question **explanations**.  
- Add **timer** and **analytics dashboard**.  
- Export results to CSV.

---

## License

MIT — see [LICENSE](LICENSE) for details.