import time
import httpx

API = "http://localhost:8000"

BASE_QS = [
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

QUESTIONS = []
for q in BASE_QS:
    QUESTIONS.append(q)
    QUESTIONS.append("Can you explain: " + q.lower())
    QUESTIONS.append("Tell me quickly, " + q.lower())
    QUESTIONS.append("In short, " + q.lower())

with httpx.Client(timeout=120.0) as client:
    for i, q in enumerate(QUESTIONS, 1):
        r = client.post(f"{API}/ask", json={"question": q})
        if r.status_code != 200:
            print(f"[{i}/100] HTTP {r.status_code}: {r.text}")
            break
        d = r.json()
        print(f"[{i}/100] hit={d['cache_hit']} ms={d['latency_ms']} sim={d['similarity']}")
        if not d["cache_hit"]:
            time.sleep(7.0)

m = httpx.get(f"{API}/metrics", timeout=30.0).json()
print("\n=== FINAL BENCHMARK (100 QUESTIONS) ===")
print(m)
