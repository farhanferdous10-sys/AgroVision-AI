import React, { useState, useEffect, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  Leaf,
  ScanLine,
  ArrowUpRight,
  ArrowRight,
  Upload,
  Camera,
  ShieldCheck,
  Sprout,
  History,
  ChartNoAxesCombined,
  MessageCircle,
  BookOpen,
  Download,
  Trash2,
  X,
  LoaderCircle,
  Check,
  Menu,
  Search,
  CircleHelp,
} from "lucide-react";
import {
  API,
  api,
  type Scan,
  type Advice,
  label,
  percent,
  saveReport,
} from "./api";
import "./styles.css";

const routes = [
  { id: "home", text: "Overview", icon: Sprout },
  { id: "detect", text: "Leaf detection", icon: ScanLine },
  { id: "advisor", text: "AI advisor", icon: MessageCircle },
  { id: "history", text: "My history", icon: History },
  { id: "analytics", text: "Analytics", icon: ChartNoAxesCombined },
  { id: "about", text: "About the model", icon: BookOpen },
];
type ModelInfo = {
  architecture: string;
  completed_epochs: number;
  configured_epochs: number;
  image_size: number;
  classes: { id: number; name: string; display_name: string }[];
  best_csv_epoch_by_map5095: Record<string, number>;
  figures: string[];
  limitations: string[];
  weights_sha256: string;
};
function ErrorBox({ text }: { text: string }) {
  return text ? (
    <div className="error" role="alert">
      {text}
    </div>
  ) : null;
}
function Spinner() {
  return <LoaderCircle className="spin" size={18} />;
}
function App() {
  const [page, setPage] = useState(location.hash.slice(1) || "home");
  const [menu, setMenu] = useState(false);
  const [model, setModel] = useState<ModelInfo | null>(null);
  const [modelError, setModelError] = useState("");
  const [selected, setSelected] = useState<Scan | null>(null);
  useEffect(() => {
    const fn = () => {
      setPage(location.hash.slice(1) || "home");
      setMenu(false);
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", fn);
    return () => window.removeEventListener("hashchange", fn);
  }, []);
  useEffect(() => {
    api<ModelInfo>("/model-info", {}, false)
      .then(setModel)
      .catch((e) => setModelError(e.message));
  }, []);
  const go = (id: string) => {
    location.hash = id;
  };
  return (
    <div className="app-shell">
      <aside className={menu ? "sidebar open" : "sidebar"}>
        <a href="#home" className="brand">
          <span className="brand-icon">
            <Leaf />
          </span>
          <span>
            AgroVision<span className="brand-ai"> AI</span>
            <small>LYCHEE HEALTH INTELLIGENCE</small>
          </span>
        </a>
        <div className="nav-label">WORKSPACE</div>
        <nav>
          {routes.map((r) => (
            <a
              key={r.id}
              href={"#" + r.id}
              className={page === r.id ? "active" : ""}
            >
              <r.icon size={19} />
              {r.text}
              {page === r.id && <span className="nav-dot" />}
            </a>
          ))}
        </nav>
        <div className="sidebar-note">
          <div className="round-icon">
            <Sprout size={21} />
          </div>
          <h3>
            Better care starts
            <br />
            with a closer look.
          </h3>
          <p>A little insight for a healthier lychee orchard.</p>
          <a href="#detect">
            Examine a leaf <ArrowUpRight size={16} />
          </a>
        </div>
        <div className="privacy">
          <ShieldCheck size={17} />
          <span>
            Private by session<small>Your images aren’t stored.</small>
          </span>
        </div>
      </aside>
      <div className="main-shell">
        <header>
          <button
            className="menu-button"
            aria-label="Toggle navigation"
            onClick={() => setMenu(!menu)}
          >
            <Menu />
          </button>
          <div className="breadcrumb">
            Workspace <span>/</span>{" "}
            <strong>
              {routes.find((r) => r.id === page)?.text || "Overview"}
            </strong>
          </div>
          <div className="header-right">
            <span className="status-dot" /> Lychee leaves only{" "}
            <span className="avatar">AV</span>
          </div>
        </header>
        <main>
          <ErrorBox text={modelError} />
          {page === "home" ? (
            <Home model={model} go={go} />
          ) : page === "detect" ? (
            <Detect onSelect={setSelected} go={go} />
          ) : page === "advisor" ? (
            <Advisor scan={selected} onUpdate={setSelected} />
          ) : page === "history" ? (
            <HistoryPage
              onSelect={setSelected}
              go={go}
              classes={model?.classes || []}
            />
          ) : page === "analytics" ? (
            <Analytics />
          ) : page === "about" ? (
            <About model={model} />
          ) : (
            <Home model={model} go={go} />
          )}
        </main>
        <footer>
          <span>
            AgroVision AI <span className="muted">/</span> From observation to
            informed action.
          </span>
          <span>Research & educational use · YOLO26n</span>
        </footer>
      </div>
    </div>
  );
}
function Home({
  model,
  go,
}: {
  model: ModelInfo | null;
  go: (p: string) => void;
}) {
  const metrics = model?.best_csv_epoch_by_map5095;
  return (
    <>
      <div className="page-heading">
        <div>
          <div className="eyebrow">GROW WITH CONFIDENCE</div>
          <h1>A clearer picture of leaf health.</h1>
          <p>Understand what your lychee leaves may be telling you.</p>
        </div>
        <span className="pill">
          <span className="status-dot" /> Precision agriculture
        </span>
      </div>
      <section className="hero">
        <div className="hero-copy">
          <div className="hero-tag">
            <Leaf size={15} /> INSIGHT, ROOTED IN AI
          </div>
          <h2>
            Small leaf.
            <br />
            Meaningful insight.
          </h2>
          <p>
            Turn a leaf photo into a closer look at potential disease, nutrient
            deficiency, and healthy growth.
          </p>
          <button className="button lime" onClick={() => go("detect")}>
            Analyze a lychee leaf <ArrowUpRight size={19} />
          </button>
          <div className="hero-fine">
            <Check size={15} /> Seven leaf conditions <span>•</span> Your
            trained YOLO26n model
          </div>
        </div>
        <div
          className="botanical"
          aria-label="Decorative lychee leaf illustration"
        >
          <svg viewBox="0 0 480 390" role="img">
            <defs>
              <linearGradient id="leaf" x1="0" y1="0" x2="1" y2="1">
                <stop stopColor="#b6d877" />
                <stop offset=".45" stopColor="#648a3c" />
                <stop offset="1" stopColor="#294e26" />
              </linearGradient>
            </defs>
            <circle cx="260" cy="200" r="165" fill="none" stroke="#ffffff16" />
            <circle cx="260" cy="200" r="125" fill="none" stroke="#ffffff10" />
            <path
              d="M128 358 Q245 228 331 56"
              stroke="#a2b67c"
              strokeWidth="5"
              fill="none"
            />
            <g fill="url(#leaf)" stroke="#86a45c" strokeWidth="1">
              <path d="M229 230 Q119 258 112 103 Q220 115 229 230Z" />
              <path d="M264 169 Q211 75 307 24 Q339 123 264 169Z" />
              <path d="M204 270 Q275 163 395 175 Q365 286 204 270Z" />
              <path d="M166 313 Q80 331 54 205 Q151 203 166 313Z" />
            </g>
            <g stroke="#c9dd9c" fill="none" opacity=".45">
              <path d="M229 230L112 103M264 169L307 24M204 270L395 175M166 313L54 205" />
              <path d="M197 194L190 142M178 169L140 165M244 249L281 250M287 225L309 198M145 288L103 280" />
            </g>
            <path
              d="M100 82h25M100 82v25M370 82h-25M370 82v25M100 307h25M100 307v-25M370 307h-25M370 307v-25"
              fill="none"
              stroke="#c6ee8b"
              strokeWidth="2"
            />
          </svg>
          <div className="leaf-caption">
            <span className="status-dot" /> OBSERVE. UNDERSTAND. ACT.
          </div>
          <span className="illustration-note">
            Botanical illustration · not a detection
          </span>
        </div>
      </section>
      <div className="section-title">
        <h2>Built on measured performance</h2>
        <a href="#about">
          Explore the model <ArrowRight size={15} />
        </a>
      </div>
      <div className="metric-grid">
        {[
          [
            "Validation precision",
            metrics?.["metrics/precision(B)"],
            "Correctness of positive detections",
          ],
          [
            "Validation recall",
            metrics?.["metrics/recall(B)"],
            "Coverage of labelled objects",
          ],
          ["mAP @ 50", metrics?.["metrics/mAP50(B)"], "At 0.50 IoU threshold"],
          [
            "mAP @ 50–95",
            metrics?.["metrics/mAP50-95(B)"],
            "Across stricter IoU thresholds",
          ],
        ].map(([name, value, desc]) => (
          <article className="metric" key={String(name)}>
            <span>{name}</span>
            <strong>{percent(value as number | undefined)}</strong>
            <small>{desc}</small>
          </article>
        ))}
      </div>
      <p className="caption">
        Supplied validation logs · epoch {metrics?.epoch ?? "—"} · not a measure
        of real-world diagnostic accuracy.
      </p>
      <div className="section-title">
        <h2>From photo to next steps</h2>
        <span className="muted">A simple, thoughtful workflow</span>
      </div>
      <div className="steps-grid">
        {[
          {
            n: "01",
            icon: Camera,
            title: "Take a closer look",
            body: "Photograph a lychee leaf in clear, even light. Keep the whole leaf in view.",
          },
          {
            n: "02",
            icon: ScanLine,
            title: "Let the model examine it",
            body: "See detected conditions, bounding boxes, and confidence for each finding.",
          },
          {
            n: "03",
            icon: MessageCircle,
            title: "Find an informed next step",
            body: "Ask the AI advisor for general guidance in English or Bengali.",
          },
        ].map((s) => (
          <article className="step" key={s.n}>
            <div className="step-top">
              <s.icon size={23} />
              <span>{s.n}</span>
            </div>
            <h3>{s.title}</h3>
            <p>{s.body}</p>
          </article>
        ))}
      </div>
      <section className="conditions">
        <div>
          <div className="eyebrow">ONE CROP. SEVEN CONDITIONS.</div>
          <h2>Focused on lychee.</h2>
          <p>
            Timely observations can help farmers seek support before leaf
            problems spread.
          </p>
        </div>
        <div className="condition-tags">
          {model?.classes.map((c) => (
            <span key={c.id}>
              <span className={c.id === 4 ? "green-dot" : "tiny-dot"} />
              {label(c.name)}
            </span>
          ))}
        </div>
      </section>
      <div className="info-note">
        <CircleHelp size={19} />
        <p>
          AI screening supports observation. It does not replace an agricultural
          expert. Uncertain findings deserve a closer examination.
        </p>
      </div>
    </>
  );
}
function Detect({
  onSelect,
  go,
}: {
  onSelect: (s: Scan) => void;
  go: (s: string) => void;
}) {
  const [file, setFile] = useState<File | null>(null),
    [preview, setPreview] = useState(""),
    [result, setResult] = useState<Scan | null>(null),
    [threshold, setThreshold] = useState(0.25),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [drag, setDrag] = useState(false),
    [boxes, setBoxes] = useState(true);
  const input = useRef<HTMLInputElement>(null),
    camera = useRef<HTMLInputElement>(null);
  useEffect(() => {
    if (!file) {
      setPreview("");
      return;
    }
    const u = URL.createObjectURL(file);
    setPreview(u);
    return () => URL.revokeObjectURL(u);
  }, [file]);
  function choose(f?: File) {
    if (!f || busy) return;
    setError("");
    setResult(null);
    if (!["image/jpeg", "image/png", "image/webp"].includes(f.type)) {
      setError("Choose a JPEG, PNG, or WebP image.");
      return;
    }
    if (f.size > 8 * 1024 * 1024) {
      setError("The image must be 8 MB or smaller.");
      return;
    }
    setFile(f);
  }
  async function analyze() {
    if (!file) return;
    setBusy(true);
    setError("");
    setResult(null);
    try {
      const form = new FormData();
      form.append("file", file);
      form.append("threshold", String(threshold));
      const s = await api<Scan>("/predict", { method: "POST", body: form });
      setResult(s);
      onSelect(s);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <PageTitle
        eyebrow="A CLOSER LOOK"
        title="Examine a lychee leaf"
        description="Upload a clear photo. Get model observations, then explore what they may mean."
      />
      <ErrorBox text={error} />
      <div className="detect-grid">
        <section className="panel">
          <div className="panel-heading">
            <h2>Leaf photograph</h2>
            <span className="pill">01 / INPUT</span>
          </div>
          <input
            ref={input}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            hidden
            onChange={(e) => choose(e.target.files?.[0])}
          />
          <input
            ref={camera}
            type="file"
            accept="image/*"
            capture="environment"
            hidden
            onChange={(e) => choose(e.target.files?.[0])}
          />
          <div
            className={"dropzone " + (drag ? "dragging" : "")}
            onDragOver={(e) => {
              e.preventDefault();
              setDrag(true);
            }}
            onDragLeave={() => setDrag(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDrag(false);
              choose(e.dataTransfer.files[0]);
            }}
          >
            {preview ? (
              <>
                <img
                  src={preview}
                  alt="Original uploaded lychee leaf"
                  className="original"
                />
                <button
                  className="button secondary small"
                  disabled={busy}
                  onClick={() => input.current?.click()}
                >
                  Choose another image
                </button>
              </>
            ) : (
              <>
                <div className="upload-icon">
                  <Upload size={30} />
                </div>
                <h3>Drop your leaf image here</h3>
                <p>JPEG, PNG or WebP · up to 8 MB / 20 MP</p>
                <button
                  className="button"
                  onClick={() => input.current?.click()}
                >
                  Browse images <ArrowUpRight size={17} />
                </button>
                <button
                  className="text-button"
                  onClick={() => camera.current?.click()}
                >
                  <Camera size={17} /> Use camera
                </button>
              </>
            )}
          </div>
          <div className="threshold">
            <label htmlFor="confidence">
              Confidence threshold <strong>{percent(threshold)}</strong>
            </label>
            <input
              id="confidence"
              type="range"
              min=".05"
              max=".95"
              step=".05"
              value={threshold}
              disabled={busy}
              onChange={(e) => setThreshold(Number(e.target.value))}
            />
            <p>A higher threshold shows fewer, more confident findings.</p>
          </div>
          <button
            className="button full"
            disabled={!file || busy}
            onClick={analyze}
          >
            {busy ? (
              <>
                <Spinner /> Examining your leaf…
              </>
            ) : (
              <>
                <ScanLine size={19} /> Analyze leaf
              </>
            )}
          </button>
          <p className="caption center">
            Your image is processed in memory and is not retained.
          </p>
        </section>
        <section className="panel results-panel">
          <div className="panel-heading">
            <h2>Model observations</h2>
            <span className="pill">02 / RESULTS</span>
          </div>
          {!result ? (
            <div className="empty">
              <ScanLine size={44} />
              <h3>
                {busy
                  ? "Looking for leaf conditions…"
                  : "A little insight starts here"}
              </h3>
              <p>
                {busy
                  ? "CPU inference is running on your supplied model."
                  : "Upload an image to see detected objects and their confidence scores."}
              </p>
            </div>
          ) : (
            <>
              <div
                className="result-image"
                style={{ aspectRatio: `${result.width}/${result.height}` }}
              >
                <img src={preview} alt="Leaf with model detection boxes" />
                {boxes && (
                  <svg
                    viewBox={`0 0 ${result.width} ${result.height}`}
                    aria-label="Detection bounding boxes"
                  >
                    {result.detections.map((d, i) => (
                      <g key={i}>
                        <rect
                          x={d.box[0]}
                          y={d.box[1]}
                          width={d.box[2] - d.box[0]}
                          height={d.box[3] - d.box[1]}
                          fill="none"
                          stroke={d.class_id === 4 ? "#afe570" : "#f4bc59"}
                          strokeWidth={Math.max(result.width / 250, 2)}
                        />
                        <text
                          x={d.box[0] + 4}
                          y={Math.max(
                            d.box[1] + result.width / 35,
                            result.width / 35,
                          )}
                          fontSize={Math.max(result.width / 40, 12)}
                          fill="white"
                          stroke="#173b2b"
                          strokeWidth={Math.max(result.width / 600, 1)}
                          paintOrder="stroke"
                        >
                          {i + 1}. {label(d.class_name)} {percent(d.confidence)}
                        </text>
                      </g>
                    ))}
                  </svg>
                )}
              </div>
              <label className="checkbox">
                <input
                  type="checkbox"
                  checked={boxes}
                  onChange={(e) => setBoxes(e.target.checked)}
                />{" "}
                Show bounding boxes
              </label>
              <div className="result-summary">
                <span>
                  <strong>{result.detections.length}</strong> objects
                </span>
                <span>
                  <strong>{result.inference_ms.toFixed(0)} ms</strong> inference
                </span>
              </div>
              {result.detections.length ? (
                result.detections.map((d, i) => (
                  <div className="finding" key={i}>
                    <span className="finding-index">{i + 1}</span>
                    <span>{label(d.class_name)}</span>
                    <strong>{percent(d.confidence)}</strong>
                  </div>
                ))
              ) : (
                <div className="info-note">
                  No confident detections. This result is inconclusive; it does
                  not mean the leaf is healthy. Try a clearer lychee leaf
                  photograph or consult an expert.
                </div>
              )}
              <div className="actions">
                <button className="button" onClick={() => go("advisor")}>
                  Ask the advisor <MessageCircle size={17} />
                </button>
                <button
                  className="button secondary"
                  onClick={() => saveReport(result)}
                >
                  <Download size={17} /> Report
                </button>
                <button className="text-button" onClick={() => window.print()}>
                  Print / PDF
                </button>
              </div>
            </>
          )}
        </section>
      </div>
      <div className="info-note">
        <ShieldCheck size={19} />
        <p>
          The model cannot verify that an image is a lychee leaf. Upload only
          lychee leaves. Confidence is a model score, not a probability of a
          confirmed diagnosis.
        </p>
      </div>
    </>
  );
}
function PageTitle({
  eyebrow,
  title,
  description,
}: {
  eyebrow: string;
  title: string;
  description: string;
}) {
  return (
    <div className="page-heading">
      <div>
        <div className="eyebrow">{eyebrow}</div>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>
    </div>
  );
}
function Advisor({
  scan,
  onUpdate,
}: {
  scan: Scan | null;
  onUpdate: (s: Scan) => void;
}) {
  const [language, setLanguage] = useState("en"),
    [question, setQuestion] = useState(
      "What do these findings mean, and what should I do next?",
    ),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  async function ask() {
    if (!scan) return;
    setBusy(true);
    setError("");
    try {
      const a = await api<Advice>("/advisor", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ detection_id: scan.id, language, question }),
      });
      onUpdate({ ...scan, advisories: [...scan.advisories, a] });
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <PageTitle
        eyebrow="FROM FINDINGS TO GUIDANCE"
        title="Your agricultural advisor"
        description="Explore your actual detection results in English or Bengali."
      />
      <div className="info-note">
        <ShieldCheck size={19} />
        <p>
          AI-generated guidance is informational. Confirm uncertain diagnoses
          with an agricultural expert. Questions and model findings are sent to
          Google Gemini; images are not sent.
        </p>
      </div>
      {!scan ? (
        <div className="panel empty">
          <MessageCircle size={44} />
          <h3>Select a leaf examination first</h3>
          <p>The advisor needs your stored detection results as context.</p>
          <a href="#detect" className="button">
            Analyze a leaf <ArrowRight size={17} />
          </a>
          <a href="#history" className="text-button">
            Or open a previous report
          </a>
        </div>
      ) : (
        <div className="advisor-grid">
          <section className="panel">
            <h2>Observation context</h2>
            <p className="caption">
              {new Date(scan.created_at).toLocaleString()}
            </p>
            {scan.detections.length ? (
              scan.detections.map((d, i) => (
                <div className="finding" key={i}>
                  <span>{label(d.class_name)}</span>
                  <strong>{percent(d.confidence)}</strong>
                </div>
              ))
            ) : (
              <p>Inconclusive: no confident detections.</p>
            )}
            <p className="caption">
              The advisor receives these saved observations. It cannot alter
              your detection record.
            </p>
            <label htmlFor="language">Response language</label>
            <select
              id="language"
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
            >
              <option value="en">English</option>
              <option value="bn">বাংলা (Bengali)</option>
            </select>
          </section>
          <section className="panel">
            <h2>Ask about your leaf</h2>
            <ErrorBox text={error} />
            <div className="advice-history">
              {scan.advisories.map((a, i) => (
                <article key={i} className="advice">
                  <div className="question">{a.question}</div>
                  <div
                    className="advice-body"
                    lang={a.language === "bn" ? "bn" : "en"}
                  >
                    {a.text}
                  </div>
                  <small>
                    AI-generated · {new Date(a.created_at).toLocaleString()}
                  </small>
                </article>
              ))}
            </div>
            <label htmlFor="question">Your question</label>
            <textarea
              id="question"
              maxLength={1500}
              rows={4}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
            />
            <button
              className="button"
              disabled={busy || !question.trim()}
              onClick={ask}
            >
              {busy ? <Spinner /> : <MessageCircle size={17} />}{" "}
              {busy ? "Preparing guidance…" : "Get guidance"}
            </button>
          </section>
        </div>
      )}
    </>
  );
}
function HistoryPage({
  onSelect,
  go,
  classes,
}: {
  onSelect: (s: Scan) => void;
  go: (s: string) => void;
  classes: ModelInfo["classes"];
}) {
  const [items, setItems] = useState<Scan[]>([]),
    [total, setTotal] = useState(0),
    [q, setQ] = useState(""),
    [filter, setFilter] = useState(""),
    [offset, setOffset] = useState(0),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(true),
    [opened, setOpened] = useState<Scan | null>(null),
    [revision, setRevision] = useState(0);
  useEffect(() => {
    let active = true;
    setBusy(true);
    const t = setTimeout(() => {
      api<{ items: Scan[]; total: number }>(
        `/history?q=${encodeURIComponent(q)}&offset=${offset}${filter ? `&class_id=${filter}` : ""}`,
      )
        .then((d) => {
          if (active) {
            setItems(d.items);
            setTotal(d.total);
            setError("");
          }
        })
        .catch((e) => {
          if (active) setError(e.message);
        })
        .finally(() => {
          if (active) setBusy(false);
        });
    }, 250);
    return () => {
      active = false;
      clearTimeout(t);
    };
  }, [q, filter, offset, revision]);
  async function remove(s: Scan) {
    if (
      !window.confirm("Permanently delete this detection and its saved advice?")
    )
      return;
    try {
      await api(`/history/${s.id}`, { method: "DELETE" });
      setOpened(null);
      setRevision((x) => x + 1);
    } catch (e) {
      setError((e as Error).message);
    }
  }
  return (
    <>
      <PageTitle
        eyebrow="YOUR OBSERVATIONS"
        title="Detection history"
        description="Revisit findings and advice from this private browser session."
      />
      <div className="info-note">
        <ShieldCheck size={19} />
        <p>
          Access is tied to this browser’s private session token for 30 days.
          Clearing browser storage loses access. Download reports you want to
          keep. Images are not retained.
        </p>
      </div>
      <div className="filters">
        <div className="search">
          <Search size={18} />
          <input
            aria-label="Search detections"
            placeholder="Search condition or date…"
            value={q}
            onChange={(e) => {
              setQ(e.target.value);
              setOffset(0);
            }}
          />
        </div>
        <select
          aria-label="Filter condition"
          value={filter}
          onChange={(e) => {
            setFilter(e.target.value);
            setOffset(0);
          }}
        >
          <option value="">All conditions</option>
          {classes.map((c) => (
            <option key={c.id} value={c.id}>
              {label(c.name)}
            </option>
          ))}
        </select>
      </div>
      <ErrorBox text={error} />
      <div className="panel">
        {busy ? (
          <div className="empty">
            <Spinner /> Loading observations…
          </div>
        ) : !items.length ? (
          <div className="empty">
            <History size={40} />
            <h3>No observations found</h3>
            <p>Analyze a leaf or adjust your filters.</p>
            <a href="#detect" className="button">
              Examine a leaf
            </a>
          </div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Findings</th>
                  <th>Objects</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {items.map((s) => (
                  <tr key={s.id}>
                    <td>{new Date(s.created_at).toLocaleString()}</td>
                    <td>
                      {s.detections.length
                        ? s.detections.map((d, i) => (
                            <span className="table-tag" key={i}>
                              {label(d.class_name)} · {percent(d.confidence)}
                            </span>
                          ))
                        : "Inconclusive"}
                    </td>
                    <td>{s.detections.length}</td>
                    <td>
                      <div className="actions">
                        <button
                          className="text-button"
                          onClick={() => setOpened(s)}
                        >
                          View report
                        </button>
                        <button
                          className="icon-button"
                          aria-label="Delete detection"
                          onClick={() => remove(s)}
                        >
                          <Trash2 size={17} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <div className="pagination">
          <span>{total} records</span>
          <button
            className="text-button"
            disabled={offset === 0}
            onClick={() => setOffset(Math.max(0, offset - 20))}
          >
            Previous
          </button>
          <button
            className="text-button"
            disabled={offset + 20 >= total}
            onClick={() => setOffset(offset + 20)}
          >
            Next
          </button>
        </div>
      </div>
      {opened && (
        <div className="modal-backdrop" onClick={() => setOpened(null)}>
          <section
            className="modal panel"
            role="dialog"
            aria-modal="true"
            aria-label="Detection report"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="panel-heading">
              <h2>Detection report</h2>
              <button
                className="icon-button"
                aria-label="Close report"
                onClick={() => setOpened(null)}
              >
                <X />
              </button>
            </div>
            <p>{new Date(opened.created_at).toLocaleString()}</p>
            <p>
              {opened.width} × {opened.height} pixels · {opened.inference_ms} ms
              · threshold {percent(opened.threshold)}
            </p>
            {opened.detections.map((d, i) => (
              <div className="finding" key={i}>
                <span>
                  {label(d.class_name)}
                  <small>Box: {d.box.join(", ")}</small>
                </span>
                <strong>{percent(d.confidence)}</strong>
              </div>
            ))}
            {!opened.detections.length && (
              <p>Inconclusive. No confident detections.</p>
            )}
            {opened.advisories.map((a, i) => (
              <p className="advice-body" key={i}>
                {a.text}
              </p>
            ))}
            <p className="caption">
              The original image is not stored. Box coordinates refer to the
              EXIF-oriented image dimensions above.
            </p>
            <div className="actions">
              <button
                className="button"
                onClick={() => {
                  onSelect(opened);
                  go("advisor");
                }}
              >
                Open advisor
              </button>
              <button
                className="button secondary"
                onClick={() => saveReport(opened)}
              >
                <Download size={17} /> Download JSON
              </button>
            </div>
          </section>
        </div>
      )}
    </>
  );
}
type Stats = {
  total_scans: number;
  total_objects: number;
  inconclusive_scans: number;
  healthy_objects: number;
  affected_objects: number;
  average_confidence: number | null;
  distribution: Record<string, number>;
  activity: Record<string, number>;
  most_frequent: string | null;
};
function Analytics() {
  const [data, setData] = useState<Stats | null>(null),
    [error, setError] = useState("");
  useEffect(() => {
    api<Stats>("/analytics")
      .then(setData)
      .catch((e) => setError(e.message));
  }, []);
  return (
    <>
      <PageTitle
        eyebrow="THE BIGGER PICTURE"
        title="Your orchard observations"
        description="Statistics calculated from your stored detection records, not a population disease survey."
      />
      <ErrorBox text={error} />
      {data ? (
        <>
          <div className="metric-grid">
            {[
              ["Leaf scans", data.total_scans],
              ["Detected objects", data.total_objects],
              ["Average confidence", percent(data.average_confidence)],
              ["Inconclusive scans", data.inconclusive_scans],
            ].map(([k, v]) => (
              <div className="metric" key={k}>
                <span>{k}</span>
                <strong>{v}</strong>
              </div>
            ))}
          </div>
          <div className="analytics-grid">
            <section className="panel">
              <h2>Condition distribution</h2>
              <p className="caption">
                Counts of detected objects, including multiple objects per scan.
              </p>
              {Object.entries(data.distribution).map(([k, v]) => (
                <div className="bar-row" key={k}>
                  <div>
                    <span>{label(k)}</span>
                    <strong>{v}</strong>
                  </div>
                  <div className="bar-track">
                    <span
                      style={{
                        width: `${(v / Math.max(...Object.values(data.distribution))) * 100}%`,
                      }}
                    />
                  </div>
                </div>
              ))}
              {!data.total_objects && (
                <p className="empty">No detected objects yet.</p>
              )}
            </section>
            <section className="panel">
              <h2>Healthy & affected observations</h2>
              <div className="health-split">
                <div>
                  <Leaf />
                  <strong>{data.healthy_objects}</strong>
                  <span>Healthy-label objects</span>
                </div>
                <div>
                  <ScanLine />
                  <strong>{data.affected_objects}</strong>
                  <span>Affected-label objects</span>
                </div>
              </div>
              <p>
                Most frequent:{" "}
                <strong>
                  {data.most_frequent
                    ? label(data.most_frequent)
                    : "No findings yet"}
                </strong>
              </p>
              <p className="caption">
                A healthy label does not rule out unobserved disease.
              </p>
            </section>
          </div>
          <section className="panel">
            <h2>Detection activity</h2>
            <p className="caption">
              Scans by UTC date · most recent 30 active days
            </p>
            <div className="activity">
              {Object.entries(data.activity)
                .slice(-30)
                .map(([date, count]) => (
                  <div key={date}>
                    <span>{count}</span>
                    <div
                      style={{
                        height: `${Math.max(4, (count / Math.max(...Object.values(data.activity))) * 120)}px`,
                      }}
                    />
                    <small>{date.slice(5)}</small>
                  </div>
                ))}
            </div>
            {!data.total_scans && (
              <p>
                No scans yet. Your activity will appear after a leaf
                examination.
              </p>
            )}
          </section>
        </>
      ) : (
        !error && <Spinner />
      )}
    </>
  );
}
function About({ model }: { model: ModelInfo | null }) {
  return (
    <>
      <PageTitle
        eyebrow="TRANSPARENT BY DESIGN"
        title="About the model"
        description="A traceable look at the supplied training artifacts, capabilities, and limitations."
      />
      {model ? (
        <>
          <section className="panel">
            <h2>YOLO26n · lychee leaf object detection</h2>
            <p>
              The supplied model is used without retraining. Class IDs are
              verified against the TorchScript export and the loaded model.
              Images are oriented using EXIF metadata and processed at a
              640-pixel inference size; returned boxes use the original oriented
              image coordinates.
            </p>
            <div className="metric-grid compact">
              <div className="metric">
                <span>Completed epochs</span>
                <strong>{model.completed_epochs}</strong>
                <small>{model.configured_epochs} configured</small>
              </div>
              <div className="metric">
                <span>Input size</span>
                <strong>{model.image_size}</strong>
                <small>pixels</small>
              </div>
              <div className="metric">
                <span>Classes</span>
                <strong>7</strong>
                <small>lychee leaf conditions</small>
              </div>
              <div className="metric">
                <span>Best CSV epoch</span>
                <strong>{model.best_csv_epoch_by_map5095.epoch}</strong>
                <small>by validation mAP50–95</small>
              </div>
            </div>
            <div className="metric-grid compact">
              {[
                ["Precision", "metrics/precision(B)"],
                ["Recall", "metrics/recall(B)"],
                ["mAP@50", "metrics/mAP50(B)"],
                ["mAP@50–95", "metrics/mAP50-95(B)"],
              ].map(([k, v]) => (
                <div className="metric" key={k}>
                  <span>{k}</span>
                  <strong>{percent(model.best_csv_epoch_by_map5095[v])}</strong>
                </div>
              ))}
            </div>
            <p className="caption">
              Source: original results.csv. These are validation metrics from
              the best recorded mAP50–95 epoch, not an independently reproduced
              test-set evaluation.
            </p>
            <a
              className="text-button"
              href={API + "/evaluation/results.csv"}
              target="_blank"
              rel="noreferrer"
            >
              Open original training CSV <ArrowUpRight size={16} />
            </a>
          </section>
          <div className="figure-grid">
            {model.figures.map((f, i) => (
              <figure className="panel" key={f}>
                <figcaption>
                  {
                    [
                      "Normalized confusion matrix",
                      "Training & validation curves",
                      "Precision–recall curve",
                      "Original validation predictions",
                    ][i]
                  }
                </figcaption>
                <a
                  href={API + "/evaluation/" + f}
                  target="_blank"
                  rel="noreferrer"
                >
                  <img
                    src={API + "/evaluation/" + f}
                    alt={f.replace(/_/g, " ")}
                    loading="lazy"
                  />
                </a>
              </figure>
            ))}
          </div>
          <section className="panel">
            <h2>Verified class mapping</h2>
            <div className="condition-tags">
              {model.classes.map((c) => (
                <span key={c.id}>
                  {c.id} · {c.name}
                </span>
              ))}
            </div>
            <h2>Limitations & responsible use</h2>
            <ul>
              {model.limitations.map((t) => (
                <li key={t}>{t}</li>
              ))}
              <li>
                Training dataset provenance, split independence, and field
                generalization have not been independently verified.
              </li>
              <li>
                Explainability heatmaps are not included; no artificial heatmaps
                are generated.
              </li>
            </ul>
            <p className="caption break">
              best.pt SHA-256: {model.weights_sha256}
            </p>
          </section>
        </>
      ) : (
        <Spinner />
      )}
    </>
  );
}

createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
