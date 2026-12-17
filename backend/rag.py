import os
import httpx
import numpy as np
from bs4 import BeautifulSoup
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from groq import Groq

class RAGEngine:
    def __init__(self):
        self.chunks = []
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    def _chunk(self, text: str, source: str, size=600, overlap=100):
        words = text.split()
        out = []
        step = max(size - overlap, 1)
        for i in range(0, len(words), step):
            piece = " ".join(words[i:i + size])
            if piece.strip():
                out.append({"text": piece, "source": source})
        return out

    def add_pdf(self, file_obj, filename: str):
        reader = PdfReader(file_obj)
        text = "\n".join(p.extract_text() or "" for p in reader.pages)
        new_chunks = self._chunk(text, filename)
        self.chunks.extend(new_chunks)
        return len(new_chunks)

    def add_url(self, url: str):
        r = httpx.get(url, timeout=10, follow_redirects=True)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        text = soup.get_text(separator=" ", strip=True)
        new_chunks = self._chunk(text, url)
        self.chunks.extend(new_chunks)
        return len(new_chunks)

    def retrieve(self, query: str, k=3):
        if not self.chunks:
            return []
        corpus = [c["text"] for c in self.chunks] + [query]
        matrix = self.vectorizer.fit_transform(corpus)
        sims = cosine_similarity(matrix[-1], matrix[:-1])[0]
        top_idx = np.argsort(sims)[::-1][:k]
        return [self.chunks[int(i)] for i in top_idx if sims[int(i)] > 0]

    def answer(self, query: str):
        docs = self.retrieve(query, k=3)
        if not docs:
            return "No matching context found. Upload a PDF or add a URL first.", [], 0

        ctx = "\n\n".join(f"[{i+1}] ({d['source']}): {d['text']}" for i, d in enumerate(docs))
        prompt = (
            "Answer strictly using the context below. Cite sources like [1], [2]. Keep it concise.\n\n"
            f"Context:\n{ctx}\n\nQuestion: {query}"
        )
        res = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        ans = res.choices[0].message.content
        tokens = res.usage.total_tokens if res.usage else 0
        sources = list({d["source"] for d in docs})
        return ans, sources, tokens
