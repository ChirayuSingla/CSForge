import { lazy, Suspense, useEffect, useRef, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Code2,
  Database,
  Play,
  RotateCcw,
} from "lucide-react";
import { api } from "../services/api";
import { useApi } from "../hooks/useApi";
import {
  Badge,
  Button,
  Card,
  ErrorMessage,
  Loading,
  PageHeading,
} from "../components/ui";
import ComplexityLab from "../modules/learning/ComplexityLab";
import RichText from "../modules/learning/RichText";
const CodeEditor = lazy(() => import("../modules/code-lab/Editor"));

export function contextBody(params: URLSearchParams) {
  return {
    company_id: params.get("company_id") || undefined,
    role: params.get("role") || "Software engineering",
  };
}
export function contextQuery(params: URLSearchParams) {
  const out = new URLSearchParams();
  for (const key of ["company_id", "role"])
    if (params.get(key)) out.set(key, params.get(key)!);
  return out.size ? "?" + out.toString() : "";
}
const tiers = ["beginner", "intermediate", "advanced", "expert"];

export default function Learning() {
  const { data, error } = useApi("/learning/catalog");
  const [params, setParams] = useSearchParams();
  const subject = params.get("subject") || "all";
  const [search, setSearch] = useState("");
  const [tier, setTier] = useState("all");
  const [published, setPublished] = useState(false);
  if (error) return <ErrorMessage message={error} />;
  if (!data) return <Loading />;
  const languages = subject.startsWith("language-");
  const topics = data.topics.filter(
    (t: any) =>
      (subject === "all"
        ? !t.subject_id.startsWith("language-")
        : t.subject_id === subject) &&
      (tier === "all" || t.tier === tier) &&
      (!published || t.deep_lessons || t.introductory_lessons) &&
      (t.title + " " + t.subtopics.join(" "))
        .toLowerCase()
        .includes(search.toLowerCase()),
  );
  const modules = data.modules.filter((m: any) =>
    topics.some((t: any) => t.module_id === m.id),
  );
  const selected = data.subjects.find((s: any) => s.id === subject);
  return (
    <>
      <PageHeading
        eyebrow={
          languages ? "CODE LAB / LANGUAGE ACADEMY" : "LEARN WITH A PURPOSE"
        }
        title={selected?.title || "Learning Academy"}
        description={
          selected?.description ||
          "Explore computer science, build an explanation, then prove it in practice."
        }
        action={
          <Button asChild variant="secondary">
            <Link to="/databases">
              <Database size={15} />
              Database playground
            </Link>
          </Button>
        }
      />
      <ContextBanner params={params} />
      <div className="learning-stats">
        <Card>
          <strong>13</strong>
          <span>academic subjects</span>
        </Card>
        <Card>
          <strong>{data.coverage.deep_lessons}</strong>
          <span>deep lessons published</span>
        </Card>
        <Card>
          <strong>{data.coverage.preserved_introductions}</strong>
          <span>preserved introductions</span>
        </Card>
        <Card>
          <strong>{data.coverage.dsa_topics_meeting_practice_minimum}</strong>
          <span>DSA topics with 5 / 5 / 5 practice</span>
        </Card>
      </div>
      <div className="academy-layout">
        <aside className="subject-sidebar">
          <div className="nav-caption">EXPLORE FREELY</div>
          {[
            { id: "all", title: "All academic subjects" },
            ...data.subjects,
          ].map((s: any) => (
            <button
              key={s.id}
              className={`subject-link ${subject === s.id ? "active" : ""}`}
              onClick={() => {
                const next = new URLSearchParams(params);
                next.set("subject", s.id);
                setParams(next);
              }}
            >
              <BookOpen size={14} />
              <span>{s.title}</span>
            </button>
          ))}
        </aside>
        <div>
          <div className="filter-bar">
            <input
              aria-label="Search curriculum"
              placeholder="Search topics and subtopics…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <select
              aria-label="Skill level"
              value={tier}
              onChange={(e) => setTier(e.target.value)}
            >
              <option value="all">Every skill level</option>
              {tiers.map((t) => (
                <option key={t}>{t}</option>
              ))}
            </select>
            <label className="check-label small">
              <input
                type="checkbox"
                checked={published}
                onChange={(e) => setPublished(e.target.checked)}
              />
              Published content
            </label>
          </div>
          <p className="muted small spaced">
            Every topic is open. Introductions and curriculum outlines are
            labelled separately; the full content overhaul is still in progress.
          </p>
          {!topics.length && (
            <Card>
              <p>No topics match these filters.</p>
            </Card>
          )}
          {modules.map((m: any) => (
            <section key={m.id} className="curriculum-level">
              <div className="section-heading">
                <div>
                  <span className="eyebrow">
                    {
                      data.subjects.find((s: any) => s.id === m.subject_id)
                        ?.title
                    }
                  </span>
                  <h2>{m.title}</h2>
                </div>
                <Badge tone="purple">{m.tier}</Badge>
              </div>
              <div className="lesson-grid">
                {topics
                  .filter((t: any) => t.module_id === m.id)
                  .map((t: any) => (
                    <Link
                      className="lesson-card"
                      key={t.id}
                      to={`/academy/${t.id}${contextQuery(params)}`}
                    >
                      <div className="section-heading">
                        <BookOpen size={17} />
                        <Badge tone={t.deep_lessons ? "green" : "neutral"}>
                          {t.deep_lessons
                            ? `${t.deep_lessons} deep lesson${t.deep_lessons > 1 ? "s" : ""}`
                            : t.introductory_lessons
                              ? "Introduction"
                              : "Outline"}
                        </Badge>
                      </div>
                      <strong>{t.title}</strong>
                      <p>{t.subtopics.join(" · ")}</p>
                      <div className="lesson-card-foot">
                        <span>
                          {t.subject_id === "dsa"
                            ? `${t.practice.Easy} E · ${t.practice.Medium} M · ${t.practice.Hard} H`
                            : "Explore topic"}
                        </span>
                        <ArrowRight size={14} />
                      </div>
                    </Link>
                  ))}
              </div>
            </section>
          ))}
        </div>
      </div>
    </>
  );
}

export function ContextBanner({ params }: { params: URLSearchParams }) {
  return params.get("company_id") ? (
    <div className="source-note">
      <BookOpen size={17} />
      <p>
        Preparing for <strong>{params.get("company_id")}</strong> ·{" "}
        {params.get("role") || "Software engineering"}. Knowledge and rewards
        are shared; this role’s learning evidence is tracked separately.{" "}
        <Link to="/academy">Open general learning</Link>
      </p>
    </div>
  ) : null;
}

export function TopicPage() {
  const { id } = useParams();
  const [params] = useSearchParams();
  const { data, error } = useApi(
    `/learning/topics/${id}${contextQuery(params)}`,
  );
  if (error) return <ErrorMessage message={error} />;
  if (!data) return <Loading />;
  return (
    <>
      <Link
        className="back-link"
        to={`/academy?subject=${data.subject_id}${contextQuery(params).replace("?", "&")}`}
      >
        ← Learning path
      </Link>
      <PageHeading
        eyebrow={`${data.subject_id.toUpperCase()} / ${data.placement?.module_id || "CURRICULUM"}`}
        title={data.title}
        description="Read the concept, test your reasoning and demonstrate the implementation."
      />
      <ContextBanner params={params} />
      <div className="lesson-layout">
        <div>
          <Card>
            <h2>Lessons in this topic</h2>
            {data.units.length ? (
              data.units.map((u: any) => (
                <Link
                  className="learning-unit-link"
                  key={u.id}
                  to={
                    u.schema_version === 2
                      ? `/learn/${u.id}${contextQuery(params)}`
                      : `/academy/legacy/${id}`
                  }
                >
                  <div>
                    <Badge tone={u.schema_version === 2 ? "green" : "neutral"}>
                      {u.schema_version === 2
                        ? u.tier
                        : "Preserved introduction"}
                    </Badge>
                    <h3>{u.title}</h3>
                    {data.progress.completed_unit_ids?.includes(u.id) && (
                      <Badge tone="green">Completed · current revision</Badge>
                    )}
                    <p className="muted small">{u.summary}</p>
                  </div>
                  <ArrowRight size={18} />
                </Link>
              ))
            ) : (
              <p className="muted spaced">
                This topic has a curriculum outline. Its detailed lessons have
                not been published yet.
              </p>
            )}
          </Card>
          <Card className="spaced">
            <h3>Concept map</h3>
            <div className="tag-row spaced">
              {data.placement?.subtopics.map((s: string) => (
                <Badge key={s}>{s}</Badge>
              ))}
            </div>
            {data.placement?.objectives.map((s: string) => (
              <p key={s} className="muted small spaced">
                {s}
              </p>
            ))}
            {data.placement?.prerequisites.length > 0 && (
              <p className="small spaced">
                Suggested background:{" "}
                {data.placement.prerequisites.map((p: string) => (
                  <Link
                    className="inline-link"
                    key={p}
                    to={`/academy/${p}${contextQuery(params)}`}
                  >
                    {p}
                  </Link>
                ))}
              </p>
            )}
          </Card>
          <Card className="spaced">
            <h3>Related practice</h3>
            <p className="muted small spaced">
              One shared bank across general learning, company preparation and
              interviews.
            </p>
            {data.practice.map((p: any) => (
              <Link
                className="learning-unit-link"
                key={p.id}
                to={`/practice/${p.id}${contextQuery(params)}`}
              >
                <span>{p.title}</span>
                <Badge tone={p.difficulty === "Hard" ? "orange" : "green"}>
                  {p.difficulty}
                </Badge>
              </Link>
            ))}
            {!data.practice.length && (
              <p className="muted spaced">
                {data.embedded_practice?.length
                  ? "Graded exercises are available inside the lessons below."
                  : "The shared question bank for this topic is incomplete."}
              </p>
            )}
            {data.embedded_practice
              ?.filter(
                (task: any) =>
                  !task.problem_id ||
                  !data.practice.some((p: any) => p.id === task.problem_id),
              )
              .map((task: any) => (
                <Link
                  key={task.unit_id + task.task_id}
                  className="learning-unit-link"
                  to={`/learn/${task.unit_id}${contextQuery(params)}#coding`}
                >
                  <span>{task.title}</span>
                  <Badge tone="purple">{task.kind} · lesson exercise</Badge>
                </Link>
              ))}
            {data.publication.unpublished_candidates > 0 && (
              <p className="coverage-gap">
                {data.publication.unpublished_candidates} candidate revisions
                await publication review.
              </p>
            )}
          </Card>
        </div>
        <div>
          <Card>
            <Badge tone={data.progress.mastered ? "green" : "neutral"}>
              {data.progress.mastered
                ? "Mastery requirements met"
                : "Learning in progress"}
            </Badge>
            <h3 className="spaced">Evidence, not page views</h3>
            <p className="muted small spaced">
              {data.progress.completed_units} of {data.progress.deep_units} deep
              lessons completed. Completion requires an assessment and every
              assigned verified exercise for the current content revision.
            </p>
            <p className="muted small spaced">
              Assessment baseline:{" "}
              {data.progress.assessment_score ?? "Unassessed"}
              {data.progress.assessment_score != null ? "%" : ""}
            </p>
            {params.get("company_id") && (
              <p className="muted small spaced">
                This role: {data.progress.scoped_stage_count} stages recorded,{" "}
                {data.progress.scoped_completed_units} units complete.
              </p>
            )}
            {data.subject_id === "dsa" && (
              <>
                <h3 className="spaced">Practice requirement</h3>
                {["Easy", "Medium", "Hard"].map((d) => (
                  <p className="small spaced" key={d}>
                    {d}: {data.progress.practice_counts[d]} available ·{" "}
                    {data.progress.solved_counts[d]} solved · 5 required
                  </p>
                ))}
              </>
            )}
            {data.progress.gaps.map((g: string) => (
              <p className="coverage-gap" key={g}>
                {g}
              </p>
            ))}
          </Card>
        </div>
      </div>
    </>
  );
}

const stages = [
  ["concept", "Concept"],
  ["theory", "Detailed theory"],
  ["implementation", "Implementation"],
  ["examples", "Worked examples"],
  ["visualization", "Visualization"],
  ["complexity", "Complexity"],
  ["coding", "Coding practice"],
  ["mcq", "Reasoning questions"],
  ["debug", "Debugging"],
  ["assessment", "Assessment"],
  ["revision", "Revision"],
  ["summary", "Progress summary"],
];

export function UnitPage() {
  const { id } = useParams();
  const [params] = useSearchParams();
  const { data, error, reload } = useApi(
    `/learning/units/${id}${contextQuery(params)}`,
  );
  const [stage, setStage] = useState(
    window.location.hash === "#coding" ? "coding" : "concept",
  );
  const [reflection, setReflection] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    setStage(window.location.hash === "#coding" ? "coding" : "concept");
    setReflection("");
    setMessage("");
  }, [id]);
  if (error) return <ErrorMessage message={error} />;
  if (!data) return <Loading />;
  const c = data.content;
  if (c.schema_version !== 2)
    return (
      <Card>
        <h2>Preserved introductory lesson</h2>
        <Button asChild className="spaced">
          <Link to={`/academy/legacy/${data.topic_id}`}>Open introduction</Link>
        </Button>
      </Card>
    );
  const section = (k: string) => c.sections.find((s: any) => s.kind === k);
  const recorded = data.evidence.filter(
    (e: any) =>
      e.context === data.context && e.data.unit_revision === data.revision,
  );
  const current = stages.findIndex((s) => s[0] === stage);
  async function saveReflection() {
    setBusy(true);
    try {
      await api(`/learning/units/${id}/evidence`, "POST", {
        ...contextBody(params),
        stage,
        reflection,
      });
      await reload();
      setMessage("Reflection saved.");
      setReflection("");
    } catch (e) {
      setMessage((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  const prose = (keys: string[]) =>
    keys.map((k) => (
      <section className="deep-section" key={k}>
        <h2>{section(k).title}</h2>
        <RichText>{section(k).body}</RichText>
      </section>
    ));
  return (
    <>
      <Link
        className="back-link"
        to={`/academy/${data.topic_id}${contextQuery(params)}`}
      >
        ← {data.topic_id} / topic
      </Link>
      <PageHeading
        eyebrow={`${data.tier.toUpperCase()} / REVISION ${data.revision}`}
        title={data.title}
        description={c.summary}
      />
      <ContextBanner params={params} />
      <div className="unit-layout">
        <nav className="unit-stages" aria-label="Lesson stages">
          {stages.map(([key, label], i) => (
            <button
              key={key}
              onClick={() => {
                setStage(key);
                setMessage("");
              }}
              className={stage === key ? "active" : ""}
            >
              <span>{String(i + 1).padStart(2, "0")}</span>
              {label}
              {recorded.some(
                (e: any) =>
                  (e.stage === key ||
                    (key === "mcq" && e.stage === "assessment") ||
                    (key === "debug" &&
                      e.stage === "coding" &&
                      e.data.exercise_type === "debug")) &&
                  (e.stage === "assessment"
                    ? e.data.score >= 80
                    : e.data.verified
                      ? e.data.passed === true
                      : true),
              ) && <CheckCircle2 size={13} />}
            </button>
          ))}
        </nav>
        <div>
          <Card className="lesson-prose deep-prose">
            <Badge tone="green">
              {String(current + 1).padStart(2, "0")} · {stages[current][1]}
            </Badge>
            {stage === "concept" && (
              <>
                {prose(["meaning", "motivation"])}
                <h3>Learning objectives</h3>
                <ul>
                  {c.objectives.map((o: string) => (
                    <li key={o}>{o}</li>
                  ))}
                </ul>
              </>
            )}
            {stage === "theory" &&
              prose([
                "internals",
                "when",
                "tradeoffs",
                "alternatives",
                "applications",
                "interview",
              ])}
            {stage === "implementation" &&
              c.implementations.map((v: any, i: number) => (
                <ExampleCode
                  key={i}
                  value={v}
                  index={i}
                  unitId={id!}
                  params={params}
                />
              ))}
            {stage === "examples" &&
              c.examples.map((e: any, i: number) => (
                <section className="deep-section" key={i}>
                  <h2>{e.title}</h2>
                  <pre className="code-block">Input: {e.input}</pre>
                  <ol>
                    {e.steps.map((s: string, j: number) => (
                      <li key={j}>{s}</li>
                    ))}
                  </ol>
                  <pre className="code-block">Output: {e.output}</pre>
                  <RichText>{e.explanation}</RichText>
                </section>
              ))}
            {stage === "visualization" && (
              <ComplexityLab simulation={c.simulation} />
            )}
            {stage === "complexity" && (
              <>
                <h2>Derive the cost</h2>
                <RichText>{c.complexity.input_size}</RichText>
                <dl className="complexity-facts">
                  <dt>Time</dt>
                  <dd>{c.complexity.time}</dd>
                  <dt>Auxiliary space</dt>
                  <dd>{c.complexity.auxiliary_space}</dd>
                  <dt>Total space</dt>
                  <dd>{c.complexity.total_space}</dd>
                </dl>
                <ol>
                  {c.complexity.derivation.map((s: string) => (
                    <li key={s}>{s}</li>
                  ))}
                </ol>
                <h3>Cases and tradeoffs</h3>
                <RichText>{c.complexity.cases}</RichText>
                <h3>Assumptions</h3>
                <RichText>{c.complexity.assumptions}</RichText>
                <ComplexityLab simulation={{ kind: "growth" }} />
              </>
            )}
            {stage === "coding" && (
              <>
                <h2>Demonstrate the implementation</h2>
                <p>
                  Sample runs help you debug. Submit all tests to record
                  verified practice. Your source is saved in Code Lab.
                </p>
                {c.code_tasks.map((t: any) => (
                  <LearningTask
                    key={t.id}
                    unitId={id!}
                    task={t}
                    params={params}
                    onGraded={reload}
                  />
                ))}
                {c.database_exercises.length > 0 && (
                  <>
                    <p>
                      Database exercises run on fresh fixtures. Your personal
                      playground data stays separate.
                    </p>
                    <div className="tag-row">
                      {c.database_exercises.map((e: string) => (
                        <Button key={e} asChild variant="secondary">
                          <Link
                            to={`/databases?exercise=${e}&unit_id=${id}${contextQuery(params).replace("?", "&")}`}
                          >
                            <Database size={14} />
                            {e}
                          </Link>
                        </Button>
                      ))}
                    </div>
                  </>
                )}
                {(data.practice_questions?.length || c.practice.length) > 0 && (
                  <>
                    <h3 className="spaced">Topic problem pack</h3>
                    <div className="tag-row">
                      {(
                        data.practice_questions ??
                        c.practice.map((identity: string) => ({
                          id: identity,
                          title: identity,
                        }))
                      ).map((p: any) => (
                        <Link
                          className="inline-link"
                          key={p.id}
                          to={`/practice/${p.id}${contextQuery(params)}`}
                        >
                          {p.title}{" "}
                          {p.difficulty && (
                            <Badge
                              tone={
                                p.difficulty === "Easy"
                                  ? "green"
                                  : p.difficulty === "Hard"
                                    ? "red"
                                    : "orange"
                              }
                            >
                              {p.difficulty}
                            </Badge>
                          )}
                        </Link>
                      ))}
                    </div>
                  </>
                )}
              </>
            )}
            {(stage === "mcq" || stage === "assessment") && (
              <UnitQuiz
                key={id}
                unit={data}
                params={params}
                onGraded={reload}
              />
            )}
            {stage === "debug" && (
              <>
                {prose(["mistakes"])}
                <h3>Diagnose before changing code</h3>
                <p>
                  Use a sample that exposes the mistake. Record the expected
                  output, run the program and compare the first state where
                  actual behavior diverges. The exercise editor retains compiler
                  diagnostics and failed test feedback.
                </p>
                <Button onClick={() => setStage("coding")}>
                  <Code2 size={14} />
                  Open the exercise
                </Button>
              </>
            )}
            {stage === "revision" && (
              <>
                <h2>Recall before rereading</h2>
                <ol>
                  {c.revision.map((s: string) => (
                    <li key={s}>{s}</li>
                  ))}
                </ol>
                <p>
                  A passing assessment schedules a review after three days;
                  subsequent passes extend the interval up to thirty days. A
                  failed assessment schedules tomorrow.
                </p>
                <Button onClick={() => setStage("assessment")}>
                  Reassess this unit
                </Button>
              </>
            )}
            {stage === "summary" && (
              <>
                <h2>Your evidence</h2>
                <p>
                  {data.progress.completed_units} of {data.progress.deep_units}{" "}
                  deep units complete in this topic. Merely opening or marking a
                  reading stage does not establish mastery.
                </p>
                <p>
                  {data.progress.mastered
                    ? "The topic mastery requirements are met."
                    : "Remaining work is shown below and on the topic page."}
                </p>
                {data.progress.gaps.map((s: string) => (
                  <p className="coverage-gap" key={s}>
                    {s}
                  </p>
                ))}
                {data.evidence.slice(0, 15).map((e: any) => (
                  <div className="history-item" key={e.id}>
                    <span>
                      {e.stage} ·{" "}
                      {e.context === "general" ? "General" : "Company role"} ·
                      rev {e.data.unit_revision}
                    </span>
                    <Badge
                      tone={
                        e.data.passed || e.data.score >= 80
                          ? "green"
                          : "neutral"
                      }
                    >
                      {e.data.score != null
                        ? `${e.data.score}%`
                        : e.data.verified
                          ? e.data.passed
                            ? "Passed"
                            : "Attempted"
                          : "Reflection"}
                    </Badge>
                  </div>
                ))}
              </>
            )}
            {[
              "concept",
              "theory",
              "implementation",
              "examples",
              "visualization",
              "complexity",
              "revision",
            ].includes(stage) && (
              <div className="reflection-box">
                <label htmlFor="reflection">
                  Explain one thing you can now reason about, and one assumption
                  you checked.
                </label>
                <textarea
                  id="reflection"
                  rows={3}
                  value={reflection}
                  onChange={(e) => setReflection(e.target.value)}
                  placeholder="Your explanation, in your own words…"
                />
                <Button
                  disabled={busy || reflection.trim().length < 20}
                  variant="secondary"
                  onClick={saveReflection}
                >
                  {busy ? "Saving…" : "Save stage reflection"}
                </Button>
                <p className="muted small">
                  Reflections track study stages. Assessments and judged
                  exercises supply verified evidence.
                </p>
              </div>
            )}
            {message && (
              <p role="status" className="muted spaced">
                {message}
              </p>
            )}
            <div className="button-row spaced">
              <Button
                variant="ghost"
                disabled={!current}
                onClick={() => setStage(stages[current - 1][0])}
              >
                ← Previous
              </Button>
              <Button
                variant="secondary"
                disabled={current === stages.length - 1}
                onClick={() => setStage(stages[current + 1][0])}
              >
                Next stage <ArrowRight size={14} />
              </Button>
            </div>
          </Card>
          <Card className="spaced">
            <h3>References and provenance</h3>
            <p className="muted small spaced">{c.provenance}</p>
            <div className="tag-row spaced">
              {c.references.map((r: any) => (
                <a
                  key={r.url}
                  className="inline-link"
                  href={r.url}
                  target="_blank"
                  rel="noreferrer"
                >
                  {r.title} ↗
                </a>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </>
  );
}

function ExampleCode({
  value,
  index,
  unitId,
  params,
}: {
  value: any;
  index: number;
  unitId: string;
  params: URLSearchParams;
}) {
  const [result, setResult] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  return (
    <section className="deep-section">
      <div className="section-heading">
        <h2>
          {value.language} · {value.filename}
        </h2>
        <Badge>Runnable example</Badge>
      </div>
      <pre className="code-block">{value.code}</pre>
      <RichText>{value.explanation}</RichText>
      {value.checker === "json" && (
        <p className="muted small spaced">
          JSON comparison ignores whitespace and key order. Integer expectations
          match exactly; floating results use 1e-9 relative/absolute tolerance.
        </p>
      )}
      {["sql", "mongodb"].includes(value.language) ? (
        <Button asChild variant="secondary">
          <Link
            to={`/databases?kind=${value.language}${contextQuery(params).replace("?", "&")}`}
          >
            Open database editor
          </Link>
        </Button>
      ) : (
        <Button
          disabled={busy}
          variant="secondary"
          onClick={async () => {
            setBusy(true);
            setError("");
            try {
              setResult(
                await api(`/learning/units/${unitId}/examples/run`, "POST", {
                  index,
                }),
              );
            } catch (e) {
              setError((e as Error).message);
            } finally {
              setBusy(false);
            }
          }}
        >
          <Play size={14} />
          {busy ? "Running…" : "Run example"}
        </Button>
      )}
      <ErrorMessage message={error} />
      {result && <ExecutionResult result={result} />}
    </section>
  );
}

export function ExecutionResult({ result }: { result: any }) {
  return (
    <div className="exercise-result" role="status">
      <Badge tone={result.passed ? "green" : "orange"}>
        {result.passed ? "Passed" : "Needs attention"}
        {result.graded ? " · graded" : " · sample run"}
      </Badge>
      {result.compilation && (
        <pre className="code-block">
          {result.compilation.stderr ||
            result.compilation.stdout ||
            `Compilation exit code: ${result.compilation.exit_code}`}
        </pre>
      )}
      {result.tests?.map((t: any, i: number) => (
        <div key={i} className="test-result">
          <strong>
            Test {i + 1} ·{" "}
            {t.hidden ? "hidden" : t.passed ? "passed" : "failed"}
          </strong>
          {t.hidden ? (
            <p className="muted small">
              {t.passed ? "Passed" : "Failed"} · private input and output
              withheld.
            </p>
          ) : (
            <pre className="code-block">
              {t.stdout || t.stderr || JSON.stringify(t, null, 2)}
              {t.expected != null ? `\nExpected: ${t.expected}` : ""}
            </pre>
          )}
        </div>
      ))}
      {result.feedback && (
        <p className="muted small spaced">{result.feedback}</p>
      )}
      {result.xp_awarded > 0 && (
        <p className="accent spaced">+{result.xp_awarded} XP</p>
      )}
    </div>
  );
}

function LearningTask({
  unitId,
  task,
  params,
  onGraded,
}: {
  unitId: string;
  task: any;
  params: URLSearchParams;
  onGraded: () => unknown;
}) {
  const [lang, setLang] = useState(Object.keys(task.starter)[0]);
  const [project, setProject] = useState<any>(null);
  const [code, setCode] = useState("");
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const start = useRef(Date.now());
  useEffect(() => {
    let active = true;
    setProject(null);
    setResult(null);
    setError("");
    api(`/learning/units/${unitId}/tasks/${task.id}/workspace`, "POST", {
      language: lang,
    })
      .then((p) => {
        if (active) {
          setProject(p);
          setCode(p.files[0].content);
        }
      })
      .catch((e) => {
        if (active) setError(e.message);
      });
    return () => {
      active = false;
    };
  }, [unitId, task.id, lang]);
  async function run(submit: boolean) {
    if (!project) return;
    setBusy(true);
    setError("");
    try {
      const files = project.files.map((f: any, i: number) => ({
        path: f.path,
        content: i === 0 ? code : f.content,
      }));
      const r = await api(
        `/learning/units/${unitId}/tasks/${task.id}/run`,
        "POST",
        {
          ...contextBody(params),
          project_id: project.id,
          files,
          submit,
          elapsed_seconds: Math.min(
            14400,
            Math.floor((Date.now() - start.current) / 1000),
          ),
        },
      );
      setResult(r);
      if (submit) await onGraded();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="embedded-exercise">
      <div className="section-heading">
        <div>
          <Badge tone="purple">{task.kind}</Badge>
          <h3 className="spaced">{task.title}</h3>
        </div>
        <select
          aria-label={`Language for ${task.title}`}
          value={lang}
          disabled={busy}
          onChange={(e) => setLang(e.target.value)}
        >
          {Object.keys(task.starter).map((l) => (
            <option key={l}>{l}</option>
          ))}
        </select>
      </div>
      <RichText>{task.instructions}</RichText>
      {task.comparison_note && (
        <p className="small muted spaced">{task.comparison_note}</p>
      )}
      <div className="sample-grid">
        {task.tests.map((t: any, i: number) => (
          <pre key={i} className="code-block">
            {`Sample ${i + 1}\nInput: ${t.stdin}\nExpected: ${t.expected}`}
          </pre>
        ))}
      </div>
      {project && (
        <>
          <div className="embedded-editor">
            <Suspense fallback={<Loading />}>
              <CodeEditor
                path={`lesson-${project.id}/${project.files[0].path}`}
                language={lang}
                value={code}
                onChange={setCode}
              />
            </Suspense>
          </div>
          <div className="button-row spaced">
            <Button
              disabled={busy}
              variant="secondary"
              onClick={() => run(false)}
            >
              <Play size={14} />
              {busy ? "Running…" : "Run samples"}
            </Button>
            <Button disabled={busy} onClick={() => run(true)}>
              Submit all {task.test_count} tests
            </Button>
            <Link
              className="inline-link"
              to={`/lab?project=${project.id}${task.problem_id ? "&problem=" + task.problem_id : ""}${contextQuery(params).replace("?", "&")}`}
            >
              Open saved project
            </Link>
            {task.problem_id && (
              <Link
                className="inline-link"
                to={`/practice/${task.problem_id}${contextQuery(params)}`}
              >
                Open shared practice question
              </Link>
            )}
          </div>
        </>
      )}
      <ErrorMessage message={error} />
      {result && <ExecutionResult result={result} />}
      <TaskSolution unitId={unitId} taskId={task.id} language={lang} />
    </section>
  );
}

function TaskSolution({
  unitId,
  taskId,
  language,
}: {
  unitId: string;
  taskId: string;
  language: string;
}) {
  const [solution, setSolution] = useState<any>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    setSolution(null);
    setError("");
  }, [unitId, taskId]);
  return (
    <div className="spaced">
      {!solution && (
        <Button
          variant="ghost"
          disabled={busy}
          onClick={async () => {
            setBusy(true);
            try {
              setSolution(
                await api(`/learning/units/${unitId}/tasks/${taskId}/solution`),
              );
            } catch (e) {
              setError((e as Error).message);
            } finally {
              setBusy(false);
            }
          }}
        >
          {busy
            ? "Loading solution…"
            : "Reveal exercise reference and reasoning"}
        </Button>
      )}
      <ErrorMessage message={error} />
      {solution && (
        <>
          <RichText>{solution.explanation}</RichText>
          <pre className="code-block">
            {solution.reference[language] || "No reference in this language."}
          </pre>
        </>
      )}
    </div>
  );
}

function UnitQuiz({
  unit,
  params,
  onGraded,
}: {
  unit: any;
  params: URLSearchParams;
  onGraded: () => unknown;
}) {
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const start = useRef(Date.now());
  return (
    <>
      <h2>Explain, predict and diagnose</h2>
      <p>
        Score at least 80% to pass this assessment. Topic mastery also requires
        verified practice; repeat passes do not grant repeat completion XP.
      </p>
      {unit.content.quiz.map((q: any, i: number) => (
        <div className="quiz-question" key={i}>
          <span className="eyebrow">
            {i + 1} / {q.kind}
          </span>
          <h3>{q.prompt}</h3>
          <div className="quiz-options">
            {q.choices.map((c: string, j: number) => (
              <button
                key={j}
                disabled={!!result || busy}
                className={`quiz-option ${answers[i] === j ? "selected" : ""} ${result ? (result.feedback[i].answer === j ? "correct" : answers[i] === j ? "incorrect" : "") : ""}`}
                onClick={() => setAnswers({ ...answers, [i]: j })}
              >
                <span>{String.fromCharCode(65 + j)}</span>
                {c}
              </button>
            ))}
          </div>
          {result && (
            <p className="quiz-feedback">{result.feedback[i].explanation}</p>
          )}
        </div>
      ))}
      <ErrorMessage message={error} />
      {!result ? (
        <Button
          disabled={
            busy || Object.keys(answers).length !== unit.content.quiz.length
          }
          onClick={async () => {
            setBusy(true);
            try {
              setResult(
                await api(`/learning/units/${unit.id}/assess`, "POST", {
                  ...contextBody(params),
                  answers: unit.content.quiz.map(
                    (_: any, i: number) => answers[i],
                  ),
                  elapsed_seconds: Math.min(
                    14400,
                    Math.floor((Date.now() - start.current) / 1000),
                  ),
                }),
              );
              await onGraded();
            } catch (e) {
              setError((e as Error).message);
            } finally {
              setBusy(false);
            }
          }}
        >
          {busy ? "Checking…" : "Submit assessment"}
        </Button>
      ) : (
        <div className="assessment-result">
          <div>
            <strong>{result.score}%</strong>
            <p>
              {result.passed
                ? "Assessment passed. Continue with verified practice."
                : "Review the explanations and try again."}
            </p>
            <p className="muted small">
              +{result.xp_awarded} XP · review{" "}
              {new Date(result.revision_due).toLocaleDateString()}
            </p>
          </div>
          <Button
            variant="secondary"
            onClick={() => {
              setAnswers({});
              setResult(null);
              start.current = Date.now();
            }}
          >
            <RotateCcw size={14} />
            Retry
          </Button>
        </div>
      )}
    </>
  );
}
