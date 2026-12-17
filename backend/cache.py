import time
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class SemanticCache:
    def __init__(self, threshold=0.68, price_per_1m_tokens_inr=5.0):
        self.threshold = threshold
        self.price_per_1m_tokens_inr = price_per_1m_tokens_inr
        self.entries = []
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        self.stats = {
            "total_queries": 0,
            "cache_hits": 0,
            "tokens_saved": 0,
            "inr_saved": 0.0,
            "hit_latencies_ms": [],
            "miss_latencies_ms": [],
        }

    def lookup(self, query: str):
        if not self.entries:
            return None, 0.0
        corpus = [e["query"] for e in self.entries] + [query]
        matrix = self.vectorizer.fit_transform(corpus)
        sims = cosine_similarity(matrix[-1], matrix[:-1])[0]
        idx = int(np.argmax(sims))
        score = float(sims[idx])
        if score >= self.threshold:
            return self.entries[idx], score
        return None, score

    def store(self, query: str, answer: str, sources: list, tokens: int):
        self.entries.append({
            "query": query,
            "answer": answer,
            "sources": sources,
            "tokens": tokens,
            "ts": time.time(),
        })

    def record_hit(self, latency_ms: float, tokens: int):
        self.stats["total_queries"] += 1
        self.stats["cache_hits"] += 1
        self.stats["tokens_saved"] += tokens
        self.stats["inr_saved"] += (tokens / 1_000_000) * self.price_per_1m_tokens_inr
        self.stats["hit_latencies_ms"].append(latency_ms)

    def record_miss(self, latency_ms: float):
        self.stats["total_queries"] += 1
        self.stats["miss_latencies_ms"].append(latency_ms)

    def get_metrics(self):
        total = self.stats["total_queries"]
        hits = self.stats["cache_hits"]
        rate = (hits / total * 100) if total > 0 else 0.0
        avg_hit = float(np.mean(self.stats["hit_latencies_ms"])) if self.stats["hit_latencies_ms"] else 0.0
        avg_miss = float(np.mean(self.stats["miss_latencies_ms"])) if self.stats["miss_latencies_ms"] else 0.0
        return {
            "total_queries": total,
            "cache_hits": hits,
            "cache_misses": total - hits,
            "hit_rate_pct": round(rate, 1),
            "tokens_saved": self.stats["tokens_saved"],
            "inr_saved": round(self.stats["inr_saved"], 4),
            "avg_hit_latency_ms": round(avg_hit, 1),
            "avg_miss_latency_ms": round(avg_miss, 1),
            "cache_size": len(self.entries),
        }
