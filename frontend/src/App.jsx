import { useState, useEffect, useRef } from "react";

// ── API Base ───────────────────────────────────────────────────────────────────
const API = "http://localhost:8000";

async function apiFetch(path, options = {}, token = null) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(API + path, { ...options, headers });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Something went wrong");
  return data;
}

// ── Icons (inline SVG) ─────────────────────────────────────────────────────────
const Icon = {
  sun: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="18" height="18"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>,
  moon: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="18" height="18"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>,
  play: <svg viewBox="0 0 24 24" fill="currentColor" width="20" height="20"><polygon points="5,3 19,12 5,21"/></svg>,
  send: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="18" height="18"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22,2 15,22 11,13 2,9"/></svg>,
  book: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="18" height="18"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>,
  back: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="18" height="18"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12,19 5,12 12,5"/></svg>,
  plus: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="20" height="20"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>,
  logout: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="18" height="18"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16,17 21,12 16,7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>,
  check: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" width="16" height="16"><polyline points="20,6 9,17 4,12"/></svg>,
  brain: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="22" height="22"><path d="M9.5 2A2.5 2.5 0 0 1 12 4.5v15a2.5 2.5 0 0 1-4.96-.46 2.5 2.5 0 0 1-2.96-3.08 3 3 0 0 1-.34-5.58 2.5 2.5 0 0 1 1.32-4.24 2.5 2.5 0 0 1 1.44-4.14Z"/><path d="M14.5 2A2.5 2.5 0 0 0 12 4.5v15a2.5 2.5 0 0 0 4.96-.46 2.5 2.5 0 0 0 2.96-3.08 3 3 0 0 0 .34-5.58 2.5 2.5 0 0 0-1.32-4.24 2.5 2.5 0 0 0-1.44-4.14Z"/></svg>,
  video: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="18" height="18"><polygon points="23,7 16,12 23,17"/><rect x="1" y="5" width="15" height="14" rx="2"/></svg>,
  star: <svg viewBox="0 0 24 24" fill="currentColor" width="14" height="14"><polygon points="12,2 15.09,8.26 22,9.27 17,14.14 18.18,21.02 12,17.77 5.82,21.02 7,14.14 2,9.27 8.91,8.26"/></svg>,
  clock: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="14" height="14"><circle cx="12" cy="12" r="10"/><polyline points="12,6 12,12 16,14"/></svg>,
};

// ── Theme CSS ──────────────────────────────────────────────────────────────────
const GlobalStyle = ({ dark }) => (
  <style>{`
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,400&family=JetBrains+Mono:wght@400;500&display=swap');

    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    :root {
      --bg:        ${dark ? "#0c0c0f" : "#f8f7f4"};
      --bg2:       ${dark ? "#141418" : "#ffffff"};
      --bg3:       ${dark ? "#1c1c22" : "#f0efe9"};
      --border:    ${dark ? "#2a2a35" : "#e2e0d8"};
      --text:      ${dark ? "#e8e6e0" : "#1a1916"};
      --text2:     ${dark ? "#8a8880" : "#6b6860"};
      --accent:    #f97316;
      --accent2:   #fb923c;
      --green:     #22c55e;
      --red:       #ef4444;
      --blue:      #3b82f6;
      --radius:    14px;
      --font:      'DM Sans', sans-serif;
      --font-head: 'Syne', sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
      --shadow:    ${dark ? "0 4px 24px rgba(0,0,0,0.4)" : "0 4px 24px rgba(0,0,0,0.08)"};
      --glow:      0 0 40px rgba(249,115,22,0.15);
    }

    html, body { height: 100%; }

    body {
      font-family: var(--font);
      background: var(--bg);
      color: var(--text);
      font-size: 15px;
      line-height: 1.6;
      transition: background 0.3s, color 0.3s;
      -webkit-font-smoothing: antialiased;
    }

    #root { height: 100%; }

    ::selection { background: var(--accent); color: white; }

    ::-webkit-scrollbar { width: 4px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }

    input, textarea, button { font-family: var(--font); }

    @keyframes fadeUp {
      from { opacity: 0; transform: translateY(16px); }
      to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeIn {
      from { opacity: 0; }
      to   { opacity: 1; }
    }
    @keyframes pulse {
      0%, 100% { opacity: 1; }
      50%       { opacity: 0.4; }
    }
    @keyframes spin {
      to { transform: rotate(360deg); }
    }

    .fade-up  { animation: fadeUp  0.4s ease both; }
    .fade-in  { animation: fadeIn  0.3s ease both; }

    .btn {
      display: inline-flex; align-items: center; gap: 8px;
      padding: 12px 22px; border-radius: var(--radius);
      font-weight: 500; font-size: 14px; cursor: pointer;
      border: none; transition: all 0.2s; white-space: nowrap;
    }
    .btn-primary {
      background: var(--accent); color: white;
    }
    .btn-primary:hover { background: var(--accent2); transform: translateY(-1px); box-shadow: var(--glow); }
    .btn-ghost {
      background: transparent; color: var(--text2); border: 1.5px solid var(--border);
    }
    .btn-ghost:hover { border-color: var(--accent); color: var(--accent); }
    .btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none !important; }

    .input {
      width: 100%; padding: 13px 16px; border-radius: var(--radius);
      background: var(--bg3); border: 1.5px solid var(--border);
      color: var(--text); font-size: 15px; outline: none;
      transition: border-color 0.2s;
    }
    .input:focus { border-color: var(--accent); }
    .input::placeholder { color: var(--text2); }

    .card {
      background: var(--bg2); border: 1.5px solid var(--border);
      border-radius: var(--radius); padding: 20px;
      box-shadow: var(--shadow);
    }

    .tag {
      display: inline-flex; align-items: center; gap: 4px;
      padding: 3px 10px; border-radius: 999px; font-size: 12px;
      font-weight: 500; background: var(--bg3); color: var(--text2);
      border: 1px solid var(--border);
    }

    code, pre {
      font-family: var(--font-mono);
      background: var(--bg3); border-radius: 8px;
    }
    code { padding: 2px 6px; font-size: 13px; }
    pre  { padding: 16px; overflow-x: auto; font-size: 13px; line-height: 1.7; }

    .spinner {
      width: 20px; height: 20px; border: 2px solid var(--border);
      border-top-color: var(--accent); border-radius: 50%;
      animation: spin 0.7s linear infinite;
    }
  `}</style>
);

// ── Navbar ─────────────────────────────────────────────────────────────────────
function Navbar({ page, setPage, token, setToken, dark, setDark }) {
  return (
    <nav style={{
      position: "sticky", top: 0, zIndex: 100,
      background: "var(--bg2)", borderBottom: "1.5px solid var(--border)",
      padding: "0 20px", height: 56,
      display: "flex", alignItems: "center", justifyContent: "space-between",
    }}>
      <button onClick={() => setPage(token ? "dashboard" : "landing")}
        style={{ background: "none", border: "none", cursor: "pointer", display: "flex", alignItems: "center", gap: 8 }}>
        <div style={{
          width: 30, height: 30, borderRadius: 8,
          background: "var(--accent)", display: "flex", alignItems: "center", justifyContent: "center",
        }}>{Icon.brain}</div>
        <span style={{ fontFamily: "var(--font-head)", fontWeight: 700, fontSize: 18, color: "var(--text)" }}>VidGuru</span>
      </button>

      <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
        <button className="btn btn-ghost" style={{ padding: "8px 10px" }} onClick={() => setDark(!dark)}>
          {dark ? Icon.sun : Icon.moon}
        </button>
        {token && (
          <>
            <button className="btn btn-ghost" style={{ padding: "8px 14px", fontSize: 13 }}
              onClick={() => setPage("dashboard")}>Dashboard</button>
            <button className="btn btn-ghost" style={{ padding: "8px 10px" }}
              onClick={() => { setToken(null); setPage("landing"); }}>
              {Icon.logout}
            </button>
          </>
        )}
        {!token && page !== "auth" && (
          <button className="btn btn-primary" style={{ padding: "8px 18px", fontSize: 13 }}
            onClick={() => setPage("auth")}>Sign in</button>
        )}
      </div>
    </nav>
  );
}

// ── Landing Page ───────────────────────────────────────────────────────────────
function Landing({ setPage }) {
  const features = [
    { icon: "👁️", title: "Sees the Video", desc: "Vision AI reads every frame — code, terminals, diagrams. Nothing is missed." },
    { icon: "🧠", title: "One-on-One Tutor", desc: "Not a Q&A bot. A real tutor that explains, then answers, then checks your understanding." },
    { icon: "⚡", title: "Built for Engineers", desc: "ROS2, Linux, algorithms, DSA — understands technical content other tools can't." },
    { icon: "🌍", title: "Any Language", desc: "Hindi, Tamil, Telugu transcripts — learns from videos in any language." },
  ];

  return (
    <div style={{ minHeight: "calc(100vh - 56px)", padding: "0 20px" }}>
      {/* Hero */}
      <div className="fade-up" style={{ textAlign: "center", padding: "64px 0 48px", maxWidth: 560, margin: "0 auto" }}>
        <div style={{
          display: "inline-flex", alignItems: "center", gap: 8,
          padding: "6px 14px", borderRadius: 999,
          background: "var(--bg3)", border: "1px solid var(--border)",
          fontSize: 12, fontWeight: 600, color: "var(--accent)",
          marginBottom: 28, letterSpacing: "0.05em", textTransform: "uppercase"
        }}>
          {Icon.star} AI tutor for engineering students
        </div>

        <h1 style={{
          fontFamily: "var(--font-head)", fontSize: "clamp(36px, 8vw, 52px)",
          fontWeight: 800, lineHeight: 1.1, marginBottom: 20,
          color: "var(--text)"
        }}>
          Learn from YouTube<br />
          <span style={{ color: "var(--accent)" }}>like never before</span>
        </h1>

        <p style={{ fontSize: 16, color: "var(--text2)", lineHeight: 1.7, marginBottom: 36 }}>
          Paste any technical YouTube video. VidGuru reads the transcript,
          sees the code on screen, and becomes your personal tutor for that video.
        </p>

        <div style={{ display: "flex", gap: 12, justifyContent: "center", flexWrap: "wrap" }}>
          <button className="btn btn-primary" style={{ fontSize: 15, padding: "14px 28px" }}
            onClick={() => setPage("auth")}>
            {Icon.play} Start Learning Free
          </button>
          <button className="btn btn-ghost" style={{ fontSize: 15, padding: "14px 28px" }}>
            See how it works
          </button>
        </div>
      </div>

      {/* Demo card */}
      <div className="fade-up card" style={{
        maxWidth: 560, margin: "0 auto 56px",
        background: "var(--bg3)", animationDelay: "0.1s",
        overflow: "hidden"
      }}>
        <div style={{ display: "flex", gap: 12, marginBottom: 16, alignItems: "flex-start" }}>
          <div style={{
            width: 36, height: 36, borderRadius: 10, background: "var(--accent)",
            display: "flex", alignItems: "center", justifyContent: "center",
            flexShrink: 0, fontSize: 16
          }}>🤖</div>
          <div style={{
            background: "var(--bg2)", borderRadius: "4px 14px 14px 14px",
            padding: "12px 16px", fontSize: 14, lineHeight: 1.6, color: "var(--text)"
          }}>
            <strong>ROS2 workspaces</strong> are directories where you keep your packages. At <span style={{ color: "var(--accent)", fontFamily: "var(--font-mono)", fontSize: 13 }}>1:20</span> in the video, the instructor runs:
            <pre style={{ margin: "10px 0 10px", fontSize: 12 }}>mkdir -p ~/ros2_ws/src{"\n"}cd ~/ros2_ws{"\n"}colcon build</pre>
            <code>colcon build</code> compiles all packages in <code>src/</code>.<br /><br />
            <em style={{ color: "var(--text2)" }}>Can you tell me — what happens if you run colcon build before adding any package?</em>
          </div>
        </div>
        <div style={{ display: "flex", gap: 12, justifyContent: "flex-end", alignItems: "flex-start" }}>
          <div style={{
            background: "var(--accent)", borderRadius: "14px 4px 14px 14px",
            padding: "12px 16px", fontSize: 14, color: "white", maxWidth: "80%"
          }}>
            It builds with no packages — just creates install/ and build/ folders?
          </div>
          <div style={{
            width: 36, height: 36, borderRadius: 10, background: "var(--bg2)",
            border: "1.5px solid var(--border)",
            display: "flex", alignItems: "center", justifyContent: "center",
            flexShrink: 0, fontSize: 16
          }}>👤</div>
        </div>
      </div>

      {/* Features */}
      <div style={{ maxWidth: 560, margin: "0 auto 64px" }}>
        <h2 style={{
          fontFamily: "var(--font-head)", fontWeight: 700, fontSize: 22,
          textAlign: "center", marginBottom: 24, color: "var(--text)"
        }}>Why VidGuru is different</h2>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
          {features.map((f, i) => (
            <div key={i} className="card fade-up" style={{ animationDelay: `${i * 0.07}s` }}>
              <div style={{ fontSize: 24, marginBottom: 8 }}>{f.icon}</div>
              <div style={{ fontFamily: "var(--font-head)", fontWeight: 600, fontSize: 14, marginBottom: 4 }}>{f.title}</div>
              <div style={{ fontSize: 13, color: "var(--text2)", lineHeight: 1.5 }}>{f.desc}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// ── Auth Page ──────────────────────────────────────────────────────────────────
function Auth({ setToken, setPage }) {
  const [isLogin, setIsLogin] = useState(true);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit() {
    setError(""); setLoading(true);
    try {
      if (isLogin) {
        const data = await apiFetch("/auth/login", {
          method: "POST", body: JSON.stringify({ username, password })
        });
        setToken(data.access_token);
        setPage("dashboard");
      } else {
        await apiFetch("/auth/register", {
          method: "POST", body: JSON.stringify({ username, password })
        });
        setIsLogin(true);
        setError("Account created! Please sign in.");
      }
    } catch (e) { setError(e.message); }
    finally { setLoading(false); }
  }

  return (
    <div style={{
      minHeight: "calc(100vh - 56px)", display: "flex",
      alignItems: "center", justifyContent: "center", padding: "24px 20px"
    }}>
      <div className="card fade-up" style={{ width: "100%", maxWidth: 400 }}>
        <div style={{ textAlign: "center", marginBottom: 28 }}>
          <div style={{
            width: 52, height: 52, borderRadius: 14, background: "var(--accent)",
            display: "flex", alignItems: "center", justifyContent: "center",
            margin: "0 auto 14px", fontSize: 22
          }}>{Icon.brain}</div>
          <h2 style={{ fontFamily: "var(--font-head)", fontWeight: 700, fontSize: 22 }}>
            {isLogin ? "Welcome back" : "Create account"}
          </h2>
          <p style={{ color: "var(--text2)", fontSize: 14, marginTop: 4 }}>
            {isLogin ? "Sign in to continue learning" : "Start your learning journey"}
          </p>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <input className="input" placeholder="Username" value={username}
            onChange={e => setUsername(e.target.value)}
            onKeyDown={e => e.key === "Enter" && handleSubmit()} />
          <input className="input" placeholder="Password" type="password" value={password}
            onChange={e => setPassword(e.target.value)}
            onKeyDown={e => e.key === "Enter" && handleSubmit()} />

          {error && (
            <div style={{
              padding: "10px 14px", borderRadius: 10, fontSize: 13,
              background: error.includes("created") ? "rgba(34,197,94,0.1)" : "rgba(239,68,68,0.1)",
              color: error.includes("created") ? "var(--green)" : "var(--red)",
              border: `1px solid ${error.includes("created") ? "rgba(34,197,94,0.2)" : "rgba(239,68,68,0.2)"}`,
            }}>{error}</div>
          )}

          <button className="btn btn-primary" style={{ width: "100%", justifyContent: "center" }}
            onClick={handleSubmit} disabled={loading}>
            {loading ? <div className="spinner" style={{ width: 16, height: 16 }} /> : (isLogin ? "Sign in" : "Create account")}
          </button>

          <button style={{ background: "none", border: "none", cursor: "pointer", color: "var(--text2)", fontSize: 13, marginTop: 4 }}
            onClick={() => { setIsLogin(!isLogin); setError(""); }}>
            {isLogin ? "Don't have an account? Sign up" : "Already have an account? Sign in"}
          </button>
        </div>
      </div>
    </div>
  );
}

// ── Dashboard ──────────────────────────────────────────────────────────────────
function Dashboard({ token, setPage, setActiveVideo }) {
  const [videos, setVideos] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Replace with real API call: apiFetch("/videos", {}, token).then(...)
    // For now using mock data
    setTimeout(() => {
      setVideos([
        { video_id: "3GbrKQ7G2P0", title: "Create and Set Up a ROS2 Workspace", duration: 498, frame_count: 27, video_type: "lecture_slides", chunks_stored: 84 },
      ]);
      setLoading(false);
    }, 400);
  }, []);

  return (
    <div style={{ maxWidth: 640, margin: "0 auto", padding: "28px 20px" }}>
      <div className="fade-up" style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 24 }}>
        <div>
          <h1 style={{ fontFamily: "var(--font-head)", fontWeight: 800, fontSize: 24 }}>My Videos</h1>
          <p style={{ color: "var(--text2)", fontSize: 14, marginTop: 2 }}>{videos.length} video{videos.length !== 1 ? "s" : ""} processed</p>
        </div>
        <button className="btn btn-primary" onClick={() => setPage("process")}>
          {Icon.plus} Add Video
        </button>
      </div>

      {loading ? (
        <div style={{ display: "flex", justifyContent: "center", padding: 48 }}>
          <div className="spinner" />
        </div>
      ) : videos.length === 0 ? (
        <div className="card fade-up" style={{ textAlign: "center", padding: "48px 24px" }}>
          <div style={{ fontSize: 40, marginBottom: 12 }}>🎬</div>
          <h3 style={{ fontFamily: "var(--font-head)", fontWeight: 600, marginBottom: 8 }}>No videos yet</h3>
          <p style={{ color: "var(--text2)", fontSize: 14, marginBottom: 20 }}>Paste a YouTube URL to start learning</p>
          <button className="btn btn-primary" onClick={() => setPage("process")}>{Icon.plus} Add your first video</button>
        </div>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          {videos.map((v, i) => (
            <div key={v.video_id} className="card fade-up" style={{ animationDelay: `${i * 0.06}s`, cursor: "pointer" }}
              onClick={() => { setActiveVideo(v); setPage("tutor"); }}>
              <div style={{ display: "flex", gap: 14, alignItems: "flex-start" }}>
                <div style={{
                  width: 48, height: 48, borderRadius: 12, background: "var(--bg3)",
                  display: "flex", alignItems: "center", justifyContent: "center",
                  flexShrink: 0, color: "var(--accent)"
                }}>{Icon.video}</div>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <h3 style={{ fontWeight: 600, fontSize: 15, marginBottom: 6, lineHeight: 1.3 }}>{v.title}</h3>
                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                    <span className="tag">{Icon.clock} {Math.floor(v.duration / 60)}m</span>
                    <span className="tag">👁️ {v.frame_count} frames</span>
                    <span className="tag">🧠 {v.chunks_stored} chunks</span>
                    <span className="tag">{v.video_type.replace("_", " ")}</span>
                  </div>
                </div>
              </div>
              <div style={{ display: "flex", gap: 10, marginTop: 14 }}>
                <button className="btn btn-primary" style={{ flex: 1, justifyContent: "center", fontSize: 13, padding: "10px" }}
                  onClick={e => { e.stopPropagation(); setActiveVideo(v); setPage("tutor"); }}>
                  {Icon.brain} Ask Tutor
                </button>
                <button className="btn btn-ghost" style={{ flex: 1, justifyContent: "center", fontSize: 13, padding: "10px" }}
                  onClick={e => { e.stopPropagation(); setActiveVideo(v); setPage("exercises"); }}>
                  {Icon.book} Practice
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

// ── Process Video Page ─────────────────────────────────────────────────────────
function ProcessVideo({ token, setPage, setActiveVideo }) {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const steps = [
    { icon: "📝", label: "Extracting transcript..." },
    { icon: "🎬", label: "Detecting scenes..." },
    { icon: "👁️", label: "Analysing frames with vision AI..." },
    { icon: "🧠", label: "Embedding into memory..." },
  ];

  async function handleProcess() {
    if (!url.trim()) return;
    setError(""); setLoading(true); setStep(1);

    const timer = setInterval(() => {
      setStep(s => s < 4 ? s + 1 : s);
    }, 8000);

    try {
      const data = await apiFetch("/video/process", {
        method: "POST", body: JSON.stringify({ url })
      }, token);
      clearInterval(timer);
      setStep(5);
      setResult(data);
    } catch (e) {
      clearInterval(timer);
      setError(e.message);
      setStep(0);
    } finally { setLoading(false); }
  }

  return (
    <div style={{ maxWidth: 560, margin: "0 auto", padding: "28px 20px" }}>
      <button className="btn btn-ghost" style={{ marginBottom: 20, padding: "8px 14px", fontSize: 13 }}
        onClick={() => setPage("dashboard")}>
        {Icon.back} Back
      </button>

      <div className="fade-up">
        <h1 style={{ fontFamily: "var(--font-head)", fontWeight: 800, fontSize: 24, marginBottom: 6 }}>Add a Video</h1>
        <p style={{ color: "var(--text2)", fontSize: 14, marginBottom: 24 }}>Paste any technical YouTube URL to start learning from it</p>
      </div>

      <div className="card fade-up" style={{ animationDelay: "0.1s" }}>
        <label style={{ fontSize: 13, fontWeight: 500, color: "var(--text2)", marginBottom: 8, display: "block" }}>
          YouTube URL
        </label>
        <input className="input" placeholder="https://youtube.com/watch?v=..."
          value={url} onChange={e => setUrl(e.target.value)}
          onKeyDown={e => e.key === "Enter" && !loading && handleProcess()}
          disabled={loading} style={{ marginBottom: 14 }} />

        <button className="btn btn-primary" style={{ width: "100%", justifyContent: "center" }}
          onClick={handleProcess} disabled={loading || !url.trim()}>
          {loading
            ? <><div className="spinner" style={{ width: 16, height: 16 }} /> Processing...</>
            : <>{Icon.play} Process Video</>}
        </button>
      </div>

      {step > 0 && step < 5 && (
        <div className="card fade-in" style={{ marginTop: 20 }}>
          <p style={{ fontSize: 13, fontWeight: 600, color: "var(--text2)", marginBottom: 14, textTransform: "uppercase", letterSpacing: "0.05em" }}>Processing</p>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {steps.map((s, i) => {
              const done    = i + 1 < step;
              const active  = i + 1 === step;
              const pending = i + 1 > step;
              return (
                <div key={i} style={{ display: "flex", alignItems: "center", gap: 12, opacity: pending ? 0.35 : 1 }}>
                  <div style={{
                    width: 28, height: 28, borderRadius: 8, flexShrink: 0,
                    background: done ? "var(--green)" : active ? "var(--accent)" : "var(--bg3)",
                    display: "flex", alignItems: "center", justifyContent: "center",
                    fontSize: done ? 14 : 16,
                    animation: active ? "pulse 1.5s ease infinite" : "none"
                  }}>
                    {done ? Icon.check : s.icon}
                  </div>
                  <span style={{ fontSize: 14, fontWeight: active ? 500 : 400, color: active ? "var(--text)" : "var(--text2)" }}>
                    {s.label}
                  </span>
                  {active && <div className="spinner" style={{ marginLeft: "auto", width: 16, height: 16 }} />}
                </div>
              );
            })}
          </div>
          <p style={{ fontSize: 12, color: "var(--text2)", marginTop: 16, textAlign: "center" }}>
            ⏱️ Vision AI takes 1-3 minutes — hang tight
          </p>
        </div>
      )}

      {step === 5 && result && (
        <div className="card fade-up" style={{ marginTop: 20, borderColor: "rgba(34,197,94,0.3)" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 16 }}>
            <div style={{ width: 32, height: 32, borderRadius: 8, background: "var(--green)", display: "flex", alignItems: "center", justifyContent: "center" }}>
              {Icon.check}
            </div>
            <span style={{ fontWeight: 600 }}>Video Ready!</span>
          </div>
          <p style={{ fontWeight: 500, marginBottom: 10, fontSize: 15 }}>{result.title}</p>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 16 }}>
            <span className="tag">{Icon.clock} {Math.floor(result.duration / 60)}m</span>
            <span className="tag">👁️ {result.frame_count} frames</span>
            <span className="tag">🧠 {result.chunks_stored} chunks</span>
          </div>
          <button className="btn btn-primary" style={{ width: "100%", justifyContent: "center" }}
            onClick={() => { setActiveVideo(result); setPage("tutor"); }}>
            {Icon.brain} Start Learning
          </button>
        </div>
      )}

      {error && (
        <div className="fade-in" style={{
          marginTop: 16, padding: "12px 16px", borderRadius: 14,
          background: "rgba(239,68,68,0.1)", color: "var(--red)",
          border: "1px solid rgba(239,68,68,0.2)", fontSize: 14
        }}>{error}</div>
      )}
    </div>
  );
}

// ── Tutor Chat Page ────────────────────────────────────────────────────────────
function TutorChat({ token, video, setPage }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);
  const inputRef  = useRef(null);

  useEffect(() => {
    setMessages([{
      role: "assistant",
      content: `I've finished processing **"${video?.title}"**. I've read the full transcript and analysed every key frame — code, terminal output, diagrams, everything.\n\nWhat would you like to understand from this video?`
    }]);
  }, [video]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function sendMessage() {
    if (!input.trim() || loading) return;
    const question = input.trim();
    setInput("");
    setMessages(m => [...m, { role: "user", content: question }]);
    setLoading(true);

    try {
      const data = await apiFetch("/chat", {
        method: "POST",
        body: JSON.stringify({ video_id: video.video_id, question, video_title: video.title })
      }, token);
      setMessages(m => [...m, { role: "assistant", content: data.answer, sources: data.sources }]);
    } catch (e) {
      setMessages(m => [...m, { role: "assistant", content: `Sorry, something went wrong: ${e.message}` }]);
    } finally { setLoading(false); }
  }

  function formatContent(text) {
    const parts = text.split(/(```[\s\S]*?```|`[^`]+`|\*\*[^*]+\*\*)/g);
    return parts.map((part, i) => {
      if (part.startsWith("```") && part.endsWith("```")) {
        const code = part.slice(3, -3).replace(/^\w+\n/, "");
        return <pre key={i}>{code}</pre>;
      }
      if (part.startsWith("`") && part.endsWith("`")) return <code key={i}>{part.slice(1, -1)}</code>;
      if (part.startsWith("**") && part.endsWith("**")) return <strong key={i}>{part.slice(2, -2)}</strong>;
      return part.split("\n").map((line, j) => (
        <span key={j}>{line}{j < part.split("\n").length - 1 && <br />}</span>
      ));
    });
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "calc(100vh - 56px)" }}>
      {/* Header */}
      <div style={{
        padding: "12px 20px", borderBottom: "1.5px solid var(--border)",
        background: "var(--bg2)", display: "flex", alignItems: "center", gap: 12
      }}>
        <button className="btn btn-ghost" style={{ padding: "7px 10px" }} onClick={() => setPage("dashboard")}>
          {Icon.back}
        </button>
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ fontWeight: 600, fontSize: 14, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
            {video?.title}
          </div>
          <div style={{ fontSize: 12, color: "var(--text2)" }}>VidGuru Tutor</div>
        </div>
        <button className="btn btn-ghost" style={{ padding: "7px 12px", fontSize: 12 }}
          onClick={() => setPage("exercises")}>
          {Icon.book} Practice
        </button>
      </div>

      {/* Messages */}
      <div style={{ flex: 1, overflowY: "auto", padding: "20px 16px", display: "flex", flexDirection: "column", gap: 16 }}>
        {messages.map((msg, i) => (
          <div key={i} className="fade-up" style={{
            display: "flex", gap: 10, alignItems: "flex-start",
            flexDirection: msg.role === "user" ? "row-reverse" : "row",
            animationDelay: `${i * 0.02}s`
          }}>
            <div style={{
              width: 32, height: 32, borderRadius: 9, flexShrink: 0,
              background: msg.role === "user" ? "var(--bg3)" : "var(--accent)",
              border: "1.5px solid var(--border)",
              display: "flex", alignItems: "center", justifyContent: "center",
              fontSize: msg.role === "user" ? 14 : 16
            }}>
              {msg.role === "user" ? "👤" : "🤖"}
            </div>

            <div style={{
              maxWidth: "80%",
              background: msg.role === "user" ? "var(--accent)" : "var(--bg2)",
              color: msg.role === "user" ? "white" : "var(--text)",
              borderRadius: msg.role === "user" ? "14px 4px 14px 14px" : "4px 14px 14px 14px",
              padding: "12px 16px",
              border: msg.role === "assistant" ? "1.5px solid var(--border)" : "none",
              fontSize: 14, lineHeight: 1.65,
            }}>
              {formatContent(msg.content)}

              {msg.sources?.length > 0 && (
                <div style={{ marginTop: 10, display: "flex", gap: 6, flexWrap: "wrap" }}>
                  {msg.sources.map((s, j) => (
                    <span key={j} style={{
                      display: "inline-flex", alignItems: "center", gap: 4,
                      padding: "3px 10px", borderRadius: 999, fontSize: 12,
                      background: "rgba(249,115,22,0.15)", color: "var(--accent)",
                      cursor: "pointer", border: "1px solid rgba(249,115,22,0.25)"
                    }}>
                      {Icon.clock} {s.timestamp_str}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="fade-in" style={{ display: "flex", gap: 10, alignItems: "flex-start" }}>
            <div style={{
              width: 32, height: 32, borderRadius: 9, background: "var(--accent)",
              display: "flex", alignItems: "center", justifyContent: "center", fontSize: 16
            }}>🤖</div>
            <div style={{
              background: "var(--bg2)", border: "1.5px solid var(--border)",
              borderRadius: "4px 14px 14px 14px", padding: "14px 18px",
              display: "flex", gap: 5, alignItems: "center"
            }}>
              {[0, 1, 2].map(j => (
                <div key={j} style={{
                  width: 7, height: 7, borderRadius: "50%", background: "var(--accent)",
                  animation: "pulse 1.2s ease infinite", animationDelay: `${j * 0.2}s`
                }} />
              ))}
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div style={{
        padding: "12px 16px", borderTop: "1.5px solid var(--border)",
        background: "var(--bg2)", display: "flex", gap: 10
      }}>
        <textarea
          ref={inputRef}
          className="input"
          placeholder="Ask anything about the video..."
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(); } }}
          rows={1}
          style={{ resize: "none", lineHeight: 1.5, paddingTop: 11 }}
        />
        <button className="btn btn-primary" style={{ padding: "11px 14px", flexShrink: 0 }}
          onClick={sendMessage} disabled={loading || !input.trim()}>
          {Icon.send}
        </button>
      </div>
    </div>
  );
}

// ── Exercises Page ─────────────────────────────────────────────────────────────
function Exercises({ token, video, setPage }) {
  const [difficulty, setDifficulty] = useState("medium");
  const [exercises, setExercises] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadExercises(diff = difficulty) {
    setLoading(true); setError("");
    try {
      const data = await apiFetch(`/video/${video?.video_id}/exercises?difficulty=${diff}`, {}, token);
      setExercises(data.exercises);
    } catch (e) { setError(e.message); }
    finally { setLoading(false); }
  }

  const levels = ["easy", "medium", "hard"];

  return (
    <div style={{ maxWidth: 640, margin: "0 auto", padding: "24px 20px" }}>
      <button className="btn btn-ghost" style={{ marginBottom: 20, padding: "8px 14px", fontSize: 13 }}
        onClick={() => setPage("tutor")}>
        {Icon.back} Back to Tutor
      </button>

      <div className="fade-up" style={{ marginBottom: 24 }}>
        <h1 style={{ fontFamily: "var(--font-head)", fontWeight: 800, fontSize: 24, marginBottom: 4 }}>Practice Exercises</h1>
        <p style={{ color: "var(--text2)", fontSize: 14 }}>{video?.title}</p>
      </div>

      <div className="card fade-up" style={{ animationDelay: "0.1s", marginBottom: 20 }}>
        <p style={{ fontSize: 13, fontWeight: 500, color: "var(--text2)", marginBottom: 12 }}>Difficulty</p>
        <div style={{ display: "flex", gap: 10 }}>
          {levels.map(l => (
            <button key={l} className={difficulty === l ? "btn btn-primary" : "btn btn-ghost"}
              style={{ flex: 1, justifyContent: "center", fontSize: 13, padding: "9px" }}
              onClick={() => setDifficulty(l)}>
              {l.charAt(0).toUpperCase() + l.slice(1)}
            </button>
          ))}
        </div>
        <button className="btn btn-primary" style={{ width: "100%", justifyContent: "center", marginTop: 14 }}
          onClick={() => loadExercises(difficulty)} disabled={loading}>
          {loading
            ? <><div className="spinner" style={{ width: 16, height: 16 }} /> Generating...</>
            : <>{Icon.book} Generate Exercises</>}
        </button>
      </div>

      {error && (
        <div style={{
          padding: "12px 16px", borderRadius: 12, marginBottom: 16,
          background: "rgba(239,68,68,0.1)", color: "var(--red)",
          border: "1px solid rgba(239,68,68,0.2)", fontSize: 14
        }}>{error}</div>
      )}

      {exercises && (
        <div className="card fade-up" style={{ animationDelay: "0.1s" }}>
          <div style={{ whiteSpace: "pre-wrap", fontSize: 14, lineHeight: 1.8, color: "var(--text)" }}>
            {exercises.split("\n").map((line, i) => {
              if (line.startsWith("EXERCISE")) return (
                <div key={i} style={{ fontFamily: "var(--font-head)", fontWeight: 700, fontSize: 15, marginTop: i > 0 ? 20 : 0, color: "var(--accent)" }}>{line}</div>
              );
              if (line.startsWith("HINT:")) return (
                <div key={i} style={{ color: "var(--text2)", fontSize: 13, marginTop: 6, fontStyle: "italic" }}>{line}</div>
              );
              return <div key={i}>{line}</div>;
            })}
          </div>
        </div>
      )}
    </div>
  );
}

// ── App Root ───────────────────────────────────────────────────────────────────
export default function App() {
  const [dark, setDark]               = useState(true);
  const [page, setPage]               = useState("dashboard");
  const [token, setToken]             = useState("test_token");
  const [activeVideo, setActiveVideo] = useState(null);

  function guardedSetPage(p) {
    const protected_ = ["dashboard", "process", "tutor", "exercises"];
    if (protected_.includes(p) && !token) { setPage("auth"); return; }
    setPage(p);
  }

  return (
    <>
      <GlobalStyle dark={dark} />
      <Navbar page={page} setPage={guardedSetPage} token={token} setToken={setToken} dark={dark} setDark={setDark} />
      {page === "landing"   && <Landing setPage={guardedSetPage} />}
      {page === "auth"      && <Auth setToken={setToken} setPage={guardedSetPage} />}
      {page === "dashboard" && <Dashboard token={token} setPage={guardedSetPage} setActiveVideo={setActiveVideo} />}
      {page === "process"   && <ProcessVideo token={token} setPage={guardedSetPage} setActiveVideo={setActiveVideo} />}
      {page === "tutor"     && <TutorChat token={token} video={activeVideo} setPage={guardedSetPage} />}
      {page === "exercises" && <Exercises token={token} video={activeVideo} setPage={guardedSetPage} />}
    </>
  );
}
