import { useEffect, useRef, useState } from "react";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { uploadPdf, askQuestion } from "./api.js";

const STORE = "rag-documents";

function loadDocs() {
  try {
    return JSON.parse(localStorage.getItem(STORE)) || [];
  } catch {
    return [];
  }
}

export default function App() {
  const [docs, setDocs] = useState(loadDocs);
  const [activeId, setActiveId] = useState(() => loadDocs()[0]?.id ?? null);
  const [chats, setChats] = useState({});
  const [question, setQuestion] = useState("");
  const [k, setK] = useState(2);
  const [uploading, setUploading] = useState(false);
  const [asking, setAsking] = useState(false);
  const [uploadError, setUploadError] = useState("");
  const endRef = useRef(null);

  const active = docs.find((d) => d.id === activeId);
  const messages = chats[activeId] || [];

  useEffect(() => {
    try {
      localStorage.setItem(STORE, JSON.stringify(docs));
    } catch {}
  }, [docs]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "end" });
  }, [messages.length, asking]);

  async function handleFile(file) {
    if (!file || uploading) return;
    setUploadError("");
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setUploadError("Choose a PDF file.");
      return;
    }
    setUploading(true);
    try {
      const res = await uploadPdf(file);
      const doc = { id: res.document_id, name: res.filename, chunks: res.total_chunks };
      setDocs((d) => [doc, ...d]);
      setActiveId(doc.id);
    } catch (err) {
      setUploadError(err.message);
    } finally {
      setUploading(false);
    }
  }

  async function handleAsk(e) {
    e.preventDefault();
    const text = question.trim();
    if (!text || !active || asking) return;
    const id = active.id;
    const add = (msg) => setChats((c) => ({ ...c, [id]: [...(c[id] || []), msg] }));
    add({ role: "question", text });
    setQuestion("");
    setAsking(true);
    try {
      const res = await askQuestion(id, text, k);
      add({ role: "answer", text: res.answer });
    } catch (err) {
      add({ role: "error", text: err.message });
      setQuestion((q) => q || text);
    } finally {
      setAsking(false);
    }
  }

  function remove(id) {
    const rest = docs.filter((d) => d.id !== id);
    setDocs(rest);
    if (id === activeId) setActiveId(rest[0]?.id ?? null);
  }

  return (
    <div className="layout">
      <aside>
        <h1>Ask your PDF</h1>
        <label
          className="drop"
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => {
            e.preventDefault();
            handleFile(e.dataTransfer.files[0]);
          }}
        >
          <input
            type="file"
            accept="application/pdf"
            disabled={uploading}
            onChange={(e) => {
              handleFile(e.target.files[0]);
              e.target.value = "";
            }}
          />
          {uploading ? "Reading and indexing…" : "Drop a PDF here or click to upload"}
        </label>
        {uploadError && <p className="error" role="alert">{uploadError}</p>}
        <ul>
          {docs.map((d) => (
            <li key={d.id} className={d.id === activeId ? "active" : ""}>
              <button className="doc" onClick={() => setActiveId(d.id)}>
                {d.name}
                <small>{d.chunks} sections</small>
              </button>
              <button className="remove" onClick={() => remove(d.id)} aria-label={`Remove ${d.name} from list`}>×</button>
            </li>
          ))}
        </ul>
      </aside>

      <main>
        <div className="thread" aria-live="polite">
          {messages.length === 0 && (
            <div className="welcome">
              <div className="page-icon" aria-hidden="true"><i /><i /><i /></div>
              <h2>{active ? "What do you want to know?" : "Start with a PDF"}</h2>
              <p>{active ? active.name : "Upload a document, then ask it questions."}</p>
              {active && (
                <div className="chips">
                  {["Summarize this document", "What are the key points?", "What skills or topics are mentioned?"].map((q) => (
                    <button key={q} type="button" onClick={() => setQuestion(q)}>{q}</button>
                  ))}
                </div>
              )}
            </div>
          )}
          {messages.map((m, i) => m.role === "answer" ? (
            <div key={i} className="answer">
              <Markdown remarkPlugins={[remarkGfm]}>{m.text}</Markdown>
            </div>
          ) : (
            <p key={i} className={m.role}>
              {m.text}
            </p>
          ))}
          {asking && <div className="typing" role="status" aria-label="Finding the answer"><i /><i /><i /></div>}
          <div ref={endRef} />
        </div>

        <form onSubmit={handleAsk}>
          <textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) handleAsk(e);
            }}
            placeholder="Type your question"
            aria-label="Question"
            maxLength={5000}
            rows={2}
            disabled={!active}
          />
          <label>
            Sections to search
            <select value={k} onChange={(e) => setK(Number(e.target.value))}>
              {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((n) => <option key={n}>{n}</option>)}
            </select>
          </label>
          <button className="ask" disabled={!active || asking || !question.trim()}>Ask</button>
        </form>
      </main>
    </div>
  );
}
