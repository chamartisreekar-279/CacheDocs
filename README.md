Copy everything below directly into your `README.md`:

# CacheDocs

A full-stack RAG (Retrieval-Augmented Generation) documentation copilot featuring a **semantic caching layer** to cut redundant LLM calls, reduce latency, and track real-time cost savings. Built with **FastAPI**, **React (Vite)**, **scikit-learn**, and **Groq**.

---

## Features

- **PDF Document Q&A (RAG):** Upload any PDF document to chunk, index, and query it with source-grounded answers powered by Groq.
- **Semantic Caching Layer:** Uses **TF-IDF vectorization** (`ngram_range=(1, 2)`, English stop words) and **cosine similarity** to detect semantically similar queries and serve cached answers immediately—skipping redundant LLM calls.
- **Live Metrics Dashboard:** Tracks **Cache Hit Rate**, **Tokens Saved**, **Estimated Cost Saved (₹)**, and **Latency (Hit vs. Miss in ms)** in real time.
- **Built-in UI Benchmark:** One-click **Run Benchmark (100)** action to stress-test the cache against repeated/paraphrased queries and populate live performance numbers directly in the dashboard.

---

## Tech Stack

- **Backend:** Python, FastAPI, Uvicorn, NumPy, scikit-learn, Groq API
- **Frontend:** React, Vite, JavaScript, CSS

---

## Project Structure

```
CacheDocs/
├── backend/
│   ├── main.py            # FastAPI server & API routes
│   ├── rag.py             # PDF parsing, chunking, retrieval & Groq LLM calls
│   ├── cache.py           # SemanticCache (TF-IDF + cosine similarity)
│   ├── benchmark.py       # Automated benchmark runner
│   └── requirements.txt   # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.jsx        # UI, PDF upload, chat & metrics dashboard
│   │   └── main.jsx       # React entry point
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

---

## How the Semantic Cache Works

1. Every incoming query is checked against previously cached queries in `SemanticCache` (`backend/cache.py`).
2. Queries are vectorized with `TfidfVectorizer(ngram_range=(1, 2), stop_words="english")` and compared using `cosine_similarity`.
3. If the highest similarity score meets or exceeds `CACHE_THRESHOLD` (default: `0.68`), it returns a **Cache Hit**—serving the cached answer and sources immediately while logging saved tokens, estimated ₹ saved, and hit latency.
4. Otherwise, it performs a **Cache Miss**—running the full RAG pipeline via Groq, storing the new query/answer pair in memory, and logging miss latency.

> **Note:** Document chunks and cache entries are stored in memory, so restarting the backend resets the cache.

---

## Local Setup

### 1. Clone the repository

```
git clone https://github.com/chamartisreekar-279/CacheDocs.git
cd CacheDocs
```

### 2. Backend Setup

```
cd backend
pip install -r requirements.txt
```

Create a `.env` file inside `backend/`:

```
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
CACHE_THRESHOLD=0.68
```

Start the FastAPI server:

```
uvicorn main:app --reload
```

### 3. Frontend Setup

Open a second terminal:

```
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`, upload a PDF, and click **Run Benchmark (100)** to see live metrics.

---

## Environment Variables

### Backend (`backend/.env`)

| Variable          | Description                                | Example              |
| ----------------- | ------------------------------------------ | -------------------- |
| `GROQ_API_KEY`    | Your Groq API key                          | `gsk_...`            |
| `GROQ_MODEL`      | Groq model identifier                      | `openai/gpt-oss-20b` |
| `CACHE_THRESHOLD` | Cosine similarity threshold for cache hits | `0.68`               |

---

## Author

**CH Sreekar**

GitHub: [@chamartisreekar-279](https://github.com/chamartisreekar-279)

After saving, run:

```
git add README.md
git commit -m "Update README for local setup"
git push
```
