import { useState, useEffect } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Code2,
  GraduationCap,
  LockKeyhole,
  RotateCcw,
  Zap,
  Bookmark,
} from "lucide-react";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import {
  Badge,
  Button,
  Card,
  ErrorMessage,
  Loading,
  PageHeading,
  Progress,
} from "../components/ui";

export default function Academy() {
  const { data, error } = useApi("/academy");
  const [params, setParams] = useSearchParams();
  const subject = params.get("subject") || "dsa";
  const [availableOnly, setAvailableOnly] = useState(false);
  if (error) return <ErrorMessage message={error} />;
  if (!data) return <Loading />;
  const topics = data.topics.filter(
    (t: any) => t.subject_id === subject && (!availableOnly || t.available),
  );
  const levels = [...new Set(topics.map((t: any) => t.level))] as string[];
  const selected =
    data.subjects.find((s: any) => s.id === subject) || data.subjects[0];
  const live = data.topics.filter(
    (t: any) => t.subject_id === subject && t.available,
  );
  const complete = live.filter((t: any) => t.completed).length;
  return (
    <>
      <PageHeading
        eyebrow="UNDERSTAND IT. MAKE IT STICK."
        title="Learning Academy"
        description="Build a foundation you can reason from, one concept at a time."
        action={
          <Badge tone="green">
            <GraduationCap size={13} />{" "}
            {data.topics.filter((t: any) => t.available).length} available
            lessons
          </Badge>
        }
      />
      <div className="academy-layout">
        <aside className="subject-sidebar">
          <div className="nav-caption">YOUR LEARNING PATHS</div>
          {data.subjects.map((s: any) => (
            <button
              key={s.id}
              className={`subject-link ${s.id === subject ? "active" : ""}`}
              onClick={() => setParams({ subject: s.id })}
            >
              <BookOpen size={15} />
              <span>{s.title}</span>
              <span>
                {
                  data.topics.filter(
                    (t: any) => t.subject_id === s.id && t.available,
                  ).length
                }
              </span>
            </button>
          ))}
        </aside>
        <div>
          <div className="academy-banner">
            <div className="section-heading">
              <div>
                <Badge tone="green">LEARNING PATH</Badge>
                <h2>{selected.title}</h2>
                <p className="muted small">{selected.description}</p>
              </div>
              <div className="path-big-icon">
                <Code2 size={35} />
              </div>
            </div>
            <div className="flex-row">
              <Progress
                value={live.length ? (complete / live.length) * 100 : 0}
              />
              <span className="small muted">
                {complete} / {live.length} lessons mastered
              </span>
            </div>
          </div>
          <div className="section-heading curriculum-heading">
            <h3>Your roadmap</h3>
            <label className="check-label small">
              <input
                type="checkbox"
                checked={availableOnly}
                onChange={(e) => setAvailableOnly(e.target.checked)}
              />{" "}
              Available lessons only
            </label>
          </div>
          {levels.map((level, i) => (
            <section className="curriculum-level" key={level}>
              <div className="level-label">
                <span>{String(i + 1).padStart(2, "0")}</span>
                <div>
                  <h3>{level.split(" · ")[1] || level}</h3>
                  <p>
                    {
                      topics.filter(
                        (t: any) => t.level === level && t.available,
                      ).length
                    }{" "}
                    lessons available
                  </p>
                </div>
              </div>
              <div className="lesson-grid">
                {topics
                  .filter((t: any) => t.level === level)
                  .map((t: any) =>
                    t.available ? (
                      <Link
                        key={t.id}
                        to={`/academy/${t.id}`}
                        className={`lesson-card ${t.completed ? "mastered" : ""}`}
                      >
                        <div className="section-heading">
                          {t.completed ? (
                            <CheckCircle2 size={18} className="accent" />
                          ) : (
                            <BookOpen size={18} />
                          )}
                          <span>
                            {t.score === null ? "NEW" : `${t.score}%`}
                          </span>
                        </div>
                        <strong>{t.title}</strong>
                        <p>Learn · trace · assess</p>
                        <div className="lesson-card-foot">
                          <span>
                            {t.completed ? "Mastered" : "40 XP on first pass"}
                          </span>
                          <ArrowRight size={14} />
                        </div>
                      </Link>
                    ) : (
                      <div
                        key={t.id}
                        className="lesson-card planned"
                        title="This topic is listed on the roadmap; its lesson is not available yet."
                      >
                        <LockKeyhole size={15} />
                        <strong>{t.title}</strong>
                        <p>On the curriculum roadmap</p>
                      </div>
                    ),
                  )}
              </div>
            </section>
          ))}
          <p className="muted small">
            Mastery requires 80% on an assessment. Roadmap topics without
            lessons are clearly marked. Available lessons contain original
            CSForge content.
          </p>
        </div>
      </div>
    </>
  );
}

export function Lesson() {
  const { id } = useParams();
  const { data: l, error, reload } = useApi(`/academy/${id}`);
  const { data: bookmarks } = useApi<any[]>("/bookmarks");
  const [tab, setTab] = useState("concept");
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [result, setResult] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [saved, setSaved] = useState(false);
  useEffect(() => {
    setSaved(
      Boolean(bookmarks?.some((b) => b.kind === "topic" && b.reference === id)),
    );
  }, [bookmarks, id]);
  useEffect(() => {
    setTab("concept");
    setAnswers({});
    setResult(null);
    setErr("");
    setSaved(false);
  }, [id]);
  if (error) return <ErrorMessage message={error} />;
  if (!l) return <Loading />;
  return (
    <>
      <Link className="back-link" to={`/academy?subject=${l.subject_id}`}>
        <ChevronLeft size={14} /> Back to learning path
      </Link>
      <PageHeading
        eyebrow={`${l.subject_id.toUpperCase()} / ${l.level}`}
        title={l.title}
        description="Understand the concept. Trace the behavior. Test your reasoning."
        action={
          <Button
            variant="secondary"
            onClick={async () => {
              try {
                const r = await api("/bookmarks", "POST", {
                  kind: "topic",
                  reference: id,
                });
                setSaved(r.saved);
              } catch (e) {
                setErr((e as Error).message);
              }
            }}
          >
            <Bookmark size={14} fill={saved ? "currentColor" : "none"} />
            {saved ? "Saved" : "Bookmark"}
          </Button>
        }
      />
      <ErrorMessage message={err} />
      <div className="tabs">
        {["concept", "exercises", "revision"].map((t) => (
          <button
            key={t}
            className={tab === t ? "active" : ""}
            onClick={() => setTab(t)}
          >
            {t === "concept"
              ? "01 · Understand"
              : t === "exercises"
                ? "02 · Put it to work"
                : "03 · Keep it fresh"}
          </button>
        ))}
      </div>
      {tab === "concept" ? (
        <div className="lesson-layout">
          <Card className="lesson-prose">
            <Badge tone="green">THE CONCEPT</Badge>
            {l.content.paragraphs.map((p: string, i: number) => (
              <p key={i}>{p}</p>
            ))}
            <h3>A concrete example</h3>
            <pre className="code-block">{l.content.code}</pre>
            <div className="button-row">
              <Button onClick={() => setTab("exercises")}>
                Try the exercises <ArrowRight size={14} />
              </Button>
              {l.content.challenge && (
                <Button asChild variant="secondary">
                  <Link to={`/practice/${l.content.challenge}`}>
                    Practice in Code Lab <Code2 size={14} />
                  </Link>
                </Button>
              )}
            </div>
          </Card>
          <div>
            <TraceSimulation visual={l.content.visual} />
            <Card className="lesson-tip">
              <Zap size={18} className="accent" />
              <h3>Explain it back</h3>
              <p>
                Before moving on, explain the example without reading the code.
                What changes with each step? What stays true?
              </p>
            </Card>
          </div>
        </div>
      ) : tab === "exercises" ? (
        <div className="assessment-wrap">
          <Card>
            <div className="section-heading">
              <div>
                <h2>Make the idea your own.</h2>
                <p className="small muted">
                  Five reasoning exercises · 80% to pass this introduction
                </p>
              </div>
              <Badge tone="green">40 XP · first pass</Badge>
            </div>
            {l.content.quiz.map((q: any, i: number) => (
              <div className="quiz-question" key={i}>
                <div className="eyebrow">
                  {String(i + 1).padStart(2, "0")} / {q.kind.toUpperCase()}
                </div>
                <h3>{q.prompt}</h3>
                <div className="quiz-options">
                  {q.choices.map((choice: string, j: number) => (
                    <button
                      key={j}
                      disabled={!!result}
                      className={`quiz-option ${answers[i] === j ? "selected" : ""} ${result ? (result.feedback[i].answer === j ? "correct" : answers[i] === j ? "incorrect" : "") : ""}`}
                      onClick={() => setAnswers({ ...answers, [i]: j })}
                    >
                      <span>{String.fromCharCode(65 + j)}</span>
                      {choice}
                    </button>
                  ))}
                </div>
                {result && (
                  <div
                    className={`quiz-feedback ${result.feedback[i].correct ? "accent" : "muted"}`}
                  >
                    {result.feedback[i].correct ? "✓ Correct. " : "↳ "}
                    {result.feedback[i].explanation}
                  </div>
                )}
              </div>
            ))}
            {!result ? (
              <Button
                disabled={
                  busy || Object.keys(answers).length !== l.content.quiz.length
                }
                onClick={async () => {
                  setBusy(true);
                  try {
                    const r = await api(`/academy/${id}/assess`, "POST", {
                      answers: l.content.quiz.map(
                        (_: any, i: number) => answers[i],
                      ),
                    });
                    setResult(r);
                    await reload();
                    setErr("");
                  } catch (e) {
                    setErr((e as Error).message);
                  } finally {
                    setBusy(false);
                  }
                }}
              >
                {busy ? "Checking…" : "Check my understanding"}{" "}
                <ArrowRight size={14} />
              </Button>
            ) : (
              <div className="assessment-result">
                <div>
                  <strong>{result.score}%</strong>
                  <p>
                    {result.passed
                      ? "Assessment passed. Continue with verified practice."
                      : "A little revision will help this stick."}
                  </p>
                  <span className="muted small">
                    {result.xp_awarded
                      ? `+${result.xp_awarded} XP · `
                      : "No repeat completion XP · "}
                    Revision scheduled for{" "}
                    {new Date(result.revision_due).toLocaleDateString()}.
                  </span>
                </div>
                <Button
                  variant="secondary"
                  onClick={() => {
                    setResult(null);
                    setAnswers({});
                  }}
                >
                  <RotateCcw size={14} /> Try again
                </Button>
              </div>
            )}
          </Card>
        </div>
      ) : (
        <div className="lesson-layout">
          <Card>
            <Badge tone="purple">RETRIEVAL PRACTICE</Badge>
            <h2 className="spaced">Recall before you reread.</h2>
            <p className="muted spaced">{l.content.revision_prompt}</p>
            <Button
              className="spaced"
              onClick={() => {
                setTab("exercises");
                setAnswers({});
                setResult(null);
              }}
            >
              Reassess this concept <ArrowRight size={14} />
            </Button>
            <p className="small muted spaced">
              A first passing result schedules revision after 3 days. Further
              passing assessments double the interval up to 30 days. A score
              below 80% schedules the next review in 1 day.
            </p>
          </Card>
          <Card>
            <h3>Assessment history</h3>
            {l.attempts.length ? (
              l.attempts.map((a: any) => (
                <div className="history-item" key={a.id}>
                  <span>{new Date(a.created_at).toLocaleString()}</span>
                  <Badge tone={a.score >= 80 ? "green" : "orange"}>
                    {a.score}%
                  </Badge>
                </div>
              ))
            ) : (
              <p className="muted small spaced">
                Your first assessment will establish a baseline.
              </p>
            )}
          </Card>
        </div>
      )}
    </>
  );
}

function TraceSimulation({ visual }: { visual: any }) {
  const [step, setStep] = useState(0);
  return (
    <Card className="simulation">
      <div className="section-heading">
        <h3>Follow the trace</h3>
        <Badge>Interactive</Badge>
      </div>
      <div className="trace-cells">
        {visual.cells.map((v: any, i: number) => (
          <div
            key={i}
            className={
              i === Math.min(step, visual.cells.length - 1)
                ? "current"
                : i < step
                  ? "visited"
                  : ""
            }
          >
            <span>{v}</span>
            <small>{i}</small>
          </div>
        ))}
      </div>
      <p className="trace-caption">{visual.steps[step]}</p>
      <div className="section-heading">
        <Button
          variant="ghost"
          aria-label="Previous simulation step"
          disabled={step === 0}
          onClick={() => setStep(step - 1)}
        >
          <ChevronLeft size={16} />
        </Button>
        <span className="small muted">
          Step {step + 1} of {visual.steps.length}
        </span>
        <Button
          variant="secondary"
          disabled={step >= visual.steps.length - 1}
          onClick={() => setStep(step + 1)}
        >
          Next <ChevronRight size={14} />
        </Button>
      </div>
      <Button variant="ghost" onClick={() => setStep(0)}>
        <RotateCcw size={12} /> Reset trace
      </Button>
    </Card>
  );
}
