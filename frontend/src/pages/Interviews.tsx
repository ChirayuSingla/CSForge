import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ArrowRight,
  Clock,
  Code2,
  History,
  MessageSquare,
  Mic,
  Play,
  Send,
  CheckCircle2,
} from "lucide-react";
import { api } from "../services/api";
import { useApi } from "../hooks/useApi";
import {
  Badge,
  Button,
  Card,
  ErrorMessage,
  Loading,
  Modal,
  PageHeading,
  Empty,
} from "../components/ui";

const topics: Record<string, string> = {
  dsa: "Data structures & algorithms",
  fundamentals: "Programming fundamentals",
  oop: "Object-oriented programming",
  dbms: "Database systems",
  os: "Operating systems",
  networks: "Computer networks",
  project: "Project discussion",
  hr: "HR conversation",
  behavioral: "Behavioral interview",
};
export default function Interviews() {
  const { data: sessions, error, reload } = useApi<any[]>("/interviews");
  const { data: problems } = useApi<any[]>("/problems");
  const [mode, setMode] = useState("guided");
  const [topic, setTopic] = useState("dsa");
  const [duration, setDuration] = useState(20);
  const [problemId, setProblemId] = useState("sorted-position");
  const [active, setActive] = useState<any>(null);
  const [answer, setAnswer] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const [now, setNow] = useState(Date.now());
  const [lang, setLang] = useState("python");
  const navigate = useNavigate();
  useEffect(() => {
    const t = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(t);
  }, []);
  const action = async (fn: () => Promise<void>) => {
    setBusy(true);
    setErr("");
    try {
      await fn();
      await reload();
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy(false);
    }
  };
  if (error) return <ErrorMessage message={error} />;
  if (!sessions) return <Loading />;
  const left = active
    ? Math.max(
        0,
        Math.floor(
          (new Date(active.created_at).getTime() +
            active.duration_minutes * 60000 -
            now) /
            1000,
        ),
      )
    : 0;
  const availableLanguages = problems?.find(
    (p) => p.id === active?.data.problem_id,
  )?.data.languages || ["python", "cpp", "c", "csharp", "java"];
  const selectedLanguage = availableLanguages.includes(lang)
    ? lang
    : availableLanguages[0];
  return (
    <>
      <PageHeading
        eyebrow="PRACTICE SHOWING YOUR THINKING"
        title="Interview Arena"
        description="A focused space to reason out loud, test your skills, and reflect."
      />
      <ErrorMessage message={err} />
      <div className="interview-layout">
        <Card>
          <div className="section-heading">
            <h2>Your next practice round</h2>
            <Mic size={22} className="accent" />
          </div>
          <p className="muted small">
            Choose a mode, set a timer, and give it your full attention.
          </p>
          <div className="interview-modes">
            {[
              {
                id: "guided",
                icon: MessageSquare,
                title: "Guided conversation",
                desc: "Offline prompts, follow-ups, and a reflection rubric.",
              },
              {
                id: "ai",
                icon: Mic,
                title: "AI mock interview",
                desc: "Adaptive questions and feedback from your configured provider.",
              },
              {
                id: "coding",
                icon: Code2,
                title: "Timed coding round",
                desc: "An original problem, isolated execution, and hidden tests.",
              },
            ].map((m) => (
              <button
                key={m.id}
                className={`mode-card ${mode === m.id ? "selected" : ""}`}
                onClick={() => setMode(m.id)}
              >
                <m.icon size={20} />
                <div>
                  <strong>{m.title}</strong>
                  <p>{m.desc}</p>
                </div>
                <span className="radio-dot" />
              </button>
            ))}
          </div>
          <div className="form-grid">
            <label>
              Focus area
              <select value={topic} onChange={(e) => setTopic(e.target.value)}>
                {Object.entries(topics).map(([id, t]) => (
                  <option key={id} value={id}>
                    {t}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Timebox
              <select
                value={duration}
                onChange={(e) => setDuration(+e.target.value)}
              >
                {[5, 10, 20, 30, 45, 60].map((n) => (
                  <option key={n} value={n}>
                    {n} minutes
                  </option>
                ))}
              </select>
            </label>
          </div>
          {mode === "coding" && (
            <label className="spaced">
              Coding challenge
              <select
                value={problemId}
                onChange={(e) => setProblemId(e.target.value)}
              >
                {problems?.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.title} · {p.difficulty}
                  </option>
                ))}
              </select>
            </label>
          )}
          <Button
            className="spaced"
            disabled={busy}
            onClick={() =>
              action(async () => {
                const session = await api("/interviews", "POST", {
                  mode,
                  topic,
                  duration_minutes: duration,
                  problem_id: mode === "coding" ? problemId : null,
                });
                setActive(session);
              })
            }
          >
            <Play size={14} /> Start practice <ArrowRight size={14} />
          </Button>
          <p className="small muted spaced">
            Guided mode works offline. AI mode sends your answers to your
            configured provider and labels evaluations as estimates. Coding
            requires Docker runtime images.
          </p>
        </Card>
        <div className="stack">
          <Card className="interview-tip">
            <Badge tone="purple">A USEFUL HABIT</Badge>
            <h2>Make your reasoning visible.</h2>
            <p>
              Clarify the problem. State your assumptions. Work through an
              example. Then discuss tradeoffs and edge cases.
            </p>
            <div className="tip-rule" />
            <p className="small muted">
              A good practice session leaves you with something specific to
              improve.
            </p>
          </Card>
          <Card>
            <div className="section-heading">
              <h3>Your track record</h3>
              <History size={17} />
            </div>
            <div className="interview-stats">
              <div>
                <strong>
                  {sessions.filter((s) => s.status === "completed").length}
                </strong>
                <span>completed rounds</span>
              </div>
              <div>
                <strong>
                  {
                    sessions.filter((s) => s.status === "active" && !s.expired)
                      .length
                  }
                </strong>
                <span>active sessions</span>
              </div>
            </div>
          </Card>
        </div>
      </div>
      <div className="section-heading spaced">
        <h2>Session history</h2>
        <Badge>{sessions.length} sessions</Badge>
      </div>
      {sessions.length ? (
        <div className="session-history">
          {sessions.map((s) => (
            <Card key={s.id}>
              <div className="flex-row">
                <div className="session-icon">
                  {s.mode === "coding" ? (
                    <Code2 size={20} />
                  ) : (
                    <MessageSquare size={20} />
                  )}
                </div>
                <div>
                  <h3>{topics[s.topic] || s.topic}</h3>
                  <p className="small muted">
                    {s.mode} · {s.duration_minutes} min ·{" "}
                    {new Date(s.created_at).toLocaleString()}
                  </p>
                </div>
                <Badge
                  tone={
                    s.status === "completed"
                      ? "green"
                      : s.expired
                        ? "orange"
                        : "neutral"
                  }
                >
                  {s.status === "completed"
                    ? "Completed"
                    : s.expired
                      ? "Timer expired"
                      : "In progress"}
                </Badge>
                <Button variant="secondary" onClick={() => setActive(s)}>
                  {s.status === "completed" ? "Review" : "Resume"}{" "}
                  <ArrowRight size={13} />
                </Button>
              </div>
            </Card>
          ))}
        </div>
      ) : (
        <Card>
          <Empty title="Your first round is waiting.">
            Choose a focused topic and begin. You can review every session here.
          </Empty>
        </Card>
      )}
      {active && (
        <Modal
          title={`${topics[active.topic]} · ${active.mode}`}
          onClose={() => setActive(null)}
        >
          <ErrorMessage message={err} />
          <div className="interview-timer">
            <Clock size={15} />
            <strong>
              {Math.floor(left / 60)}:{String(left % 60).padStart(2, "0")}
            </strong>
            <span>
              {active.status === "completed"
                ? "Session complete"
                : left
                  ? "remaining"
                  : "Timebox ended"}
            </span>
          </div>
          {active.mode === "coding" ? (
            <div>
              <p className="muted small spaced">
                Solve{" "}
                {problems?.find((p) => p.id === active.data.problem_id)
                  ?.title || active.data.problem_id}{" "}
                in Code Lab. Submit before the server deadline.
              </p>
              {active.status === "active" && left > 0 && (
                <>
                  <label className="spaced">
                    Language
                    <select
                      value={selectedLanguage}
                      onChange={(e) => setLang(e.target.value)}
                    >
                      {availableLanguages.map((language: string) => (
                        <option key={language} value={language}>
                          {
                            (
                              {
                                python: "Python",
                                cpp: "C++",
                                c: "C",
                                csharp: "C#",
                                java: "Java",
                              } as Record<string, string>
                            )[language]
                          }
                        </option>
                      ))}
                    </select>
                  </label>
                  <Button
                    disabled={busy}
                    className="spaced"
                    onClick={() =>
                      action(async () => {
                        const p = await api(
                          `/problems/${active.data.problem_id}/workspace`,
                          "POST",
                          { language: selectedLanguage },
                        );
                        navigate(
                          `/lab?project=${p.id}&problem=${active.data.problem_id}&interview=${active.id}`,
                        );
                      })
                    }
                  >
                    <Code2 size={14} /> Open assessment workspace
                  </Button>
                </>
              )}
            </div>
          ) : (
            <>
              <div className="interview-transcript">
                {active.data.messages.map((m: any, i: number) => (
                  <div
                    key={i}
                    className={`transcript-message ${m.role === "you" ? "you" : ""}`}
                  >
                    <span>{m.role === "you" ? "YOU" : "INTERVIEWER"}</span>
                    <p>{m.content}</p>
                  </div>
                ))}
              </div>
              {active.status === "active" && left > 0 && (
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    void action(async () => {
                      setActive(
                        await api(`/interviews/${active.id}/answer`, "POST", {
                          answer,
                        }),
                      );
                      setAnswer("");
                    });
                  }}
                >
                  <label>
                    Your response
                    <textarea
                      required
                      maxLength={12000}
                      value={answer}
                      onChange={(e) => setAnswer(e.target.value)}
                      placeholder="Explain your thinking with a concrete example…"
                    />
                  </label>
                  <Button type="submit" disabled={busy || !answer.trim()}>
                    <Send size={14} /> Send response
                  </Button>
                </form>
              )}
            </>
          )}
          {active.status === "active" && (
            <Button
              className="spaced"
              variant="secondary"
              disabled={busy}
              onClick={() =>
                action(async () =>
                  setActive(
                    await api(`/interviews/${active.id}/finish`, "POST", {}),
                  ),
                )
              }
            >
              <CheckCircle2 size={14} /> Finish & review
            </Button>
          )}
          {active.data.feedback && (
            <div className="interview-feedback">
              <h3>What to take forward</h3>
              <p>{active.data.feedback.summary}</p>
              {active.data.feedback.source && (
                <Badge tone="orange">{active.data.feedback.source}</Badge>
              )}
              {active.data.feedback.covered && (
                <p>
                  <strong>Concept terms mentioned:</strong>{" "}
                  {active.data.feedback.covered.join(", ") ||
                    "None of the rubric terms"}
                </p>
              )}
              {active.data.feedback.review && (
                <p>
                  <strong>Worth revisiting:</strong>{" "}
                  {active.data.feedback.review.join(", ") ||
                    "Check your claims against worked examples."}
                </p>
              )}
              {active.data.feedback.word_count !== undefined && (
                <p className="muted small">
                  {active.data.feedback.word_count} words across your responses.
                  Keyword coverage does not prove technical accuracy.
                </p>
              )}
              {["strengths", "improvements", "revision_topics"].map(
                (key) =>
                  active.data.feedback[key]?.length > 0 && (
                    <div key={key}>
                      <h4>{key.replace("_", " ")}</h4>
                      <ul>
                        {active.data.feedback[key].map(
                          (s: string, i: number) => (
                            <li key={i}>{s}</li>
                          ),
                        )}
                      </ul>
                    </div>
                  ),
              )}
            </div>
          )}
        </Modal>
      )}
    </>
  );
}
