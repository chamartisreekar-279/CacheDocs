import os
import time
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv()

from cache import SemanticCache
from rag import RAGEngine

app = FastAPI(title="CacheDocs API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

cache = SemanticCache(threshold=float(os.getenv("CACHE_THRESHOLD", "0.68")))
rag = RAGEngine()

BENCH_BASE_QS = [
    "What is the main topic of this document?",
    "How is installation done?",
    "What are the prerequisites?",
    "How do I configure environment variables?",
    "What authentication method is used?",
    "What are the rate limits?",
    "How are errors handled?",
    "What endpoints are available?",
    "How do I deploy this?",
    "What database is recommended?",
    "How does caching work?",
    "What is the pricing model?",
    "Are there any known limitations?",
    "How do I run tests?",
    "What version is documented?",
    "How do I contribute?",
    "What license does it use?",
    "How is logging configured?",
    "What security features are included?",
    "How do I contact support?",
    "What are the system requirements?",
    "How do I reset my credentials?",
    "Can this scale horizontally?",
    "How are updates released?",
    "What are the best practices?",
]

class UrlInput(BaseModel):
    url: str

class AskInput(BaseModel):
    question: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ingest/pdf")
async def ingest_pdf(file: UploadFile = File(...)):
    count = rag.add_pdf(file.file, file.filename)
    return {"source": file.filename, "chunks_added": count}

@app.post("/ingest/url")
def ingest_url(body: UrlInput):
    try:
        count = rag.add_url(body.url)
        return {"source": body.url, "chunks_added": count}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/ask")
def ask(body: AskInput):
    t0 = time.perf_counter()
    hit, score = cache.lookup(body.question)
    if hit:
        ms = (time.perf_counter() - t0) * 1000
        cache.record_hit(ms, hit["tokens"])
        return {
            "answer": hit["answer"],
            "sources": hit["sources"],
            "cache_hit": True,
            "similarity": round(score, 3),
            "latency_ms": round(ms, 1),
            "tokens_used": 0,
        }

    try:
        ans, sources, tokens = rag.answer(body.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    ms = (time.perf_counter() - t0) * 1000
    cache.store(body.question, ans, sources, tokens)
    cache.record_miss(ms)
    return {
        "answer": ans,
        "sources": sources,
        "cache_hit": False,
        "similarity": round(score, 3),
        "latency_ms": round(ms, 1),
        "tokens_used": tokens,
    }

@app.get("/metrics")
def metrics():
    return cache.get_metrics()

@app.post("/benchmark")
def run_benchmark():
    if not rag.chunks:
        raise HTTPException(status_code=400, detail="Upload a PDF or add a URL first.")

    questions = []
    for q in BENCH_BASE_QS:
        questions.append(q)
        questions.append("Can you explain: " + q.lower())
        questions.append("Tell me quickly, " + q.lower())
        questions.append("In short, " + q.lower())

    for q in questions:
        t0 = time.perf_counter()
        hit, score = cache.lookup(q)
        if hit:
            ms = (time.perf_counter() - t0) * 1000
            cache.record_hit(ms, hit["tokens"])
            continue
        try:
            ans, sources, tokens = rag.answer(q)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"LLM error: {e}")
        ms = (time.perf_counter() - t0) * 1000
        cache.store(q, ans, sources, tokens)
        cache.record_miss(ms)
        time.sleep(2.0)

    return cache.get_metrics()
