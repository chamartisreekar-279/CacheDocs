import { useState, useEffect } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function App() {
  const [url, setUrl] = useState("");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(false);
  const [benching, setBenching] = useState(false);

  const loadMetrics = async () => {
    try {
      const r = await fetch(`${API}/metrics`);
      setMetrics(await r.json());
    } catch {}
  };

  useEffect(() => {
    loadMetrics();
  }, []);

  const uploadPdf = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    await fetch(`${API}/ingest/pdf`, { method: "POST", body: fd });
    alert(`Indexed ${file.name}`);
  };

  const ingestUrl = async () => {
    if (!url.trim()) return;
    await fetch(`${API}/ingest/url`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    setUrl("");
    alert("URL indexed");
  };

  const ask = async (e) => {
    e.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    const r = await fetch(`${API}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await r.json();
    setMessages((prev) => [{ q: question, ...data }, ...prev]);
    setQuestion("");
    setLoading(false);
    loadMetrics();
  };

  const runBenchmark = async () => {
    setBenching(true);
    try {
      const r = await fetch(`${API}/benchmark`, { method: "POST" });
      const data = await r.json();
      if (!r.ok) {
        alert(data.detail || "Benchmark failed");
      } else {
        setMetrics(data);
      }
    } catch {
      alert("Could not reach backend");
    }
    setBenching(false);
  };

  return (
    <div style={{ maxWidth: 960, margin: "0 auto", padding: 24, fontFamily: "system-ui, sans-serif", color: "#f3f4f6" }}>
      <h1 style={{ marginBottom: 4 }}>CacheDocs</h1>
      <p style={{ color: "#9ca3af", marginTop: 0 }}>RAG Docs Copilot with a Semantic Cache on top</p>

      {metrics && (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12, margin: "20px 0" }}>
          <Card label="Cache Hit Rate" value={`${metrics.hit_rate_pct}%`} />
          <Card label="Tokens Saved" value={metrics.tokens_saved} />
          <Card label="₹ Saved" value={`₹${metrics.inr_saved}`} />
          <Card label="Latency (Hit / Miss)" value={`${metrics.avg_hit_latency_ms} / ${metrics.avg_miss_latency_ms} ms`} />
        </div>
      )}

      <div style={{ display: "flex", gap: 12, marginBottom: 16, alignItems: "center", flexWrap: "wrap" }}>
        <input type="file" accept=".pdf" onChange={uploadPdf} />
        <input
          placeholder="https://example.com/docs"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          style={{ flex: 1, minWidth: 200, padding: 8, background: "#181819", color: "#fff", border: "1px solid #2e2e30", borderRadius: 6 }}
        />
        <button onClick={ingestUrl} style={{ padding: "8px 14px", borderRadius: 6, cursor: "pointer" }}>Add URL</button>
        <button
          onClick={runBenchmark}
          disabled={benching}
          style={{ padding: "8px 14px", borderRadius: 6, cursor: "pointer" }}
        >
          {benching ? "Running 100..." : "Run Benchmark (100)"}
        </button>
      </div>

      <form onSubmit={ask} style={{ display: "flex", gap: 8, marginBottom: 24 }}>
        <input
          placeholder="Ask something about your docs..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          style={{ flex: 1, padding: 10, background: "#181819", color: "#fff", border: "1px solid #2e2e30", borderRadius: 6 }}
        />
        <button type="submit" disabled={loading} style={{ padding: "10px 18px", borderRadius: 6, cursor: "pointer" }}>
          {loading ? "..." : "Ask"}
        </button>
      </form>

      {messages.map((m, i) => (
        <div key={i} style={{ background: "#181819", padding: 16, borderRadius: 8, marginBottom: 12, border: "1px solid #2e2e30" }}>
          <div style={{ fontWeight: 600 }}>{m.q}</div>
          <p style={{ lineHeight: 1.5 }}>{m.answer}</p>
          <div style={{ fontSize: 12, color: "#9ca3af" }}>
            {m.cache_hit ? "⚡ CACHE HIT" : "🤖 LLM CALL"} • {m.latency_ms} ms • sim: {m.similarity} • Sources: {m.sources.join(", ")}
          </div>
        </div>
      ))}
    </div>
  );
}

function Card({ label, value }) {
  return (
    <div style={{ background: "#181819", padding: 16, borderRadius: 8, border: "1px solid #2e2e30" }}>
      <div style={{ fontSize: 12, color: "#9ca3af" }}>{label}</div>
      <div style={{ fontSize: 22, fontWeight: 700, marginTop: 4 }}>{value}</div>
    </div>
  );
}
