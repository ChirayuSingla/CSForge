import { useEffect, useState } from "react";
import {
  Link,
  useNavigate,
  useParams,
  useSearchParams,
} from "react-router-dom";
import { ContextBanner, contextBody, contextQuery } from "./Learning";
import RichText from "../modules/learning/RichText";
import {
  ArrowRight,
  Bookmark,
  ChevronLeft,
  Code2,
  Filter,
  Search,
  Lightbulb,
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
  PageHeading,
  Empty,
} from "../components/ui";
export default function Practice() {
  const { data: problems, error } = useApi<any[]>("/problems");
  const { data: bookmarks, reload } = useApi<any[]>("/bookmarks");
  const [search, setSearch] = useState("");
  const [difficulty, setDifficulty] = useState("All difficulties");
  const [topic, setTopic] = useState("All topics");
  const [pattern, setPattern] = useState("All patterns");
  const [status, setStatus] = useState("All statuses");
  const [savedOnly, setSavedOnly] = useState(false);
  const [err, setErr] = useState("");
  if (error) return <ErrorMessage message={error} />;
  if (!problems) return <Loading />;
  const saved = new Set(
    bookmarks?.filter((b) => b.kind === "problem").map((b) => b.reference),
  );
  const filtered = problems.filter(
    (p) =>
      p.title.toLowerCase().includes(search.toLowerCase()) &&
      (difficulty === "All difficulties" || p.difficulty === difficulty) &&
      (topic === "All topics" || p.topics.includes(topic)) &&
      (pattern === "All patterns" || p.pattern === pattern) &&
      (status === "All statuses" || p.status === status) &&
      (!savedOnly || saved.has(p.id)),
  );
  return (
    <>
      <PageHeading
        eyebrow="DELIBERATE PRACTICE, REAL PROGRESS"
        title="LeetCode Practice"
        description="Learn the patterns behind the problems. Build the habit of solving."
        action={
          <Badge tone="green">
            {problems.filter((p) => p.status === "solved").length} /{" "}
            {problems.length} solved
          </Badge>
        }
      />
      <div className="source-note">
        <Code2 size={17} />
        <p>
          Practice original CSForge problems and attributed, licensed exercises.
          Difficulty ratings describe the expected local approach. Sources and
          adaptations are listed on each problem.
        </p>
      </div>
      <ErrorMessage message={err} />
      <Card className="problem-library">
        <div className="filter-bar">
          <div className="input-icon">
            <Search size={15} />
            <input
              aria-label="Search problems"
              placeholder="Find your next challenge…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <select
            aria-label="Difficulty"
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value)}
          >
            {["All difficulties", "Easy", "Medium", "Hard"].map((v) => (
              <option key={v} value={v}>
                {v.replace("_", " ")}
              </option>
            ))}
          </select>
          <select
            aria-label="Topic"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
          >
            {["All topics", ...new Set(problems.flatMap((p) => p.topics))].map(
              (v) => (
                <option key={v}>{v}</option>
              ),
            )}
          </select>
          <select
            aria-label="Pattern"
            value={pattern}
            onChange={(e) => setPattern(e.target.value)}
          >
            {["All patterns", ...new Set(problems.map((p) => p.pattern))].map(
              (v) => (
                <option key={v}>{v}</option>
              ),
            )}
          </select>
          <select
            aria-label="Status"
            value={status}
            onChange={(e) => setStatus(e.target.value)}
          >
            {[
              "All statuses",
              "solved",
              "attempted",
              "needs_revision",
              "unsolved",
            ].map((v) => (
              <option key={v} value={v}>
                {v.replaceAll("_", " ")}
              </option>
            ))}
          </select>
          <Button
            variant={savedOnly ? "default" : "secondary"}
            aria-label="Filter bookmarked problems"
            onClick={() => setSavedOnly(!savedOnly)}
          >
            <Bookmark size={15} />
          </Button>
        </div>
        <div className="section-heading">
          <p className="muted small">{filtered.length} problems to explore</p>
          <span className="flex-row small muted">
            <Filter size={12} /> Practice with intention
          </span>
        </div>
        <div className="table-scroll">
          <table className="problem-table">
            <thead>
              <tr>
                <th>Status</th>
                <th>Problem</th>
                <th>Difficulty</th>
                <th>Topic / pattern</th>
                <th>Attempts</th>
                <th>Save</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((p) => (
                <tr key={p.id}>
                  <td>
                    {p.status === "solved" ? (
                      <CheckCircle2 size={17} className="accent" />
                    ) : (
                      <span
                        className={`problem-status ${p.status}`}
                        title={p.status.replace("_", " ")}
                        aria-label={p.status.replace("_", " ")}
                      />
                    )}
                  </td>
                  <td>
                    <Link to={`/practice/${p.id}`}>
                      <strong>{p.title}</strong>
                      <span>
                        {p.data.license
                          ? `${p.data.source} · ${p.data.license}`
                          : "Original CSForge"}
                      </span>
                    </Link>
                  </td>
                  <td>
                    <Badge
                      tone={
                        p.difficulty === "Easy"
                          ? "green"
                          : p.difficulty === "Medium"
                            ? "orange"
                            : "red"
                      }
                    >
                      {p.difficulty}
                    </Badge>
                  </td>
                  <td>
                    <span className="topic-name">
                      {p.topic.replaceAll("-", " ")}
                    </span>
                    <small>{p.pattern}</small>
                  </td>
                  <td className="muted">{p.attempts}</td>
                  <td>
                    <Button
                      variant="ghost"
                      aria-label={`${saved.has(p.id) ? "Unsave" : "Save"} ${p.title}`}
                      onClick={async () => {
                        try {
                          await api("/bookmarks", "POST", {
                            kind: "problem",
                            reference: p.id,
                          });
                          await reload();
                        } catch (e) {
                          setErr((e as Error).message);
                        }
                      }}
                    >
                      <Bookmark
                        size={15}
                        fill={saved.has(p.id) ? "currentColor" : "none"}
                        className={saved.has(p.id) ? "accent" : ""}
                      />
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {!filtered.length && (
          <Empty title="No problems match these filters.">
            Try another topic, difficulty, or status.
          </Empty>
        )}
      </Card>
    </>
  );
}

export function ProblemDetail() {
  const { id } = useParams();
  const [params] = useSearchParams();
  const { data: p, error } = useApi(`/problems/${id}`);
  const [hints, setHints] = useState<string[]>([]);
  const [solution, setSolution] = useState<any>(null);
  const [lang, setLang] = useState("python");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();
  useEffect(() => {
    setHints([]);
    setSolution(null);
  }, [id]);
  if (error) return <ErrorMessage message={error} />;
  if (!p) return <Loading />;
  const languages = p.data.languages || [
    "python",
    "cpp",
    "c",
    "csharp",
    "java",
  ];
  const selectedLanguage = languages.includes(lang) ? lang : languages[0];
  return (
    <>
      <Link className="back-link" to="/practice">
        <ChevronLeft size={14} /> Problem library
      </Link>
      <PageHeading
        eyebrow={
          p.data.license ? "ATTRIBUTED PRACTICE" : "ORIGINAL CSFORGE PRACTICE"
        }
        title={p.title}
        description={`${p.topic.replaceAll("-", " ")} · ${p.pattern}`}
        action={
          <Badge tone={p.difficulty === "Easy" ? "green" : "orange"}>
            {p.difficulty}
          </Badge>
        }
      />
      <ErrorMessage message={err} />
      <ContextBanner params={params} />
      {p.data.lesson_unit_id && (
        <Link
          className="back-link"
          to={`/learn/${p.data.lesson_unit_id}${contextQuery(params)}`}
        >
          <ChevronLeft size={14} /> Open the accompanying lesson
        </Link>
      )}
      <div className="lesson-layout">
        <Card className="problem-description">
          <h3>The challenge</h3>
          <RichText>{p.data.description}</RichText>
          <h3>Input and output</h3>
          <p>{p.data.contract}</p>
          <h3>Constraints</h3>
          <RichText>{p.data.constraints}</RichText>
          <h3>Examples</h3>
          {p.data.examples.map((ex: any, i: number) => (
            <div className="example-grid" key={i}>
              <div>
                <span className="eyebrow">INPUT</span>
                <pre>{ex.stdin || "(empty)"}</pre>
              </div>
              <div>
                <span className="eyebrow">OUTPUT</span>
                <pre>{ex.expected || "(empty line)"}</pre>
              </div>
            </div>
          ))}
          <p className="small muted">
            Source: {p.data.source}. {p.data.attribution}. Hidden tests are
            evaluated by your local backend; sample runs alone do not award
            completion.
          </p>
          {p.data.source_url && (
            <p className="small spaced">
              <a
                className="inline-link"
                href={p.data.source_url}
                target="_blank"
                rel="noreferrer"
              >
                Pinned source revision
              </a>{" "}
              · {p.data.license} license
            </p>
          )}
          {p.data.adaptation && (
            <p className="small muted spaced">{p.data.adaptation}</p>
          )}
        </Card>
        <div className="stack">
          <Card>
            <h3>Make it work.</h3>
            <p className="muted small spaced">
              Write a complete stdin/stdout program in your chosen language.
            </p>
            <label className="spaced">
              Programming language
              <select
                value={selectedLanguage}
                onChange={(e) => setLang(e.target.value)}
              >
                {languages.map((language: string) => (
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
              className="spaced"
              disabled={busy}
              onClick={async () => {
                setBusy(true);
                try {
                  const project = await api(
                    `/problems/${id}/workspace`,
                    "POST",
                    { language: selectedLanguage, ...contextBody(params) },
                  );
                  navigate(
                    `/lab?project=${project.id}&problem=${id}&session=${project.practice_session_id}${contextQuery(params).replace("?", "&")}`,
                  );
                } catch (e) {
                  setErr((e as Error).message);
                } finally {
                  setBusy(false);
                }
              }}
            >
              <Code2 size={15} /> Open in Code Lab <ArrowRight size={14} />
            </Button>
          </Card>
          <Card>
            <div className="section-heading">
              <h3>A nudge, not the answer.</h3>
              <Lightbulb size={18} className="accent" />
            </div>
            <p className="muted small">
              Try your approach first. Reveal one hint at a time.
            </p>
            {hints.map((h, i) => (
              <div key={i} className="hint">
                <strong>Hint {i + 1}</strong>
                <p>{h}</p>
              </div>
            ))}
            <Button
              variant="secondary"
              className="spaced"
              disabled={hints.length >= 3}
              onClick={async () => {
                try {
                  const r = await api(`/problems/${id}/hint`, "POST", {
                    level: hints.length + 1,
                  });
                  setHints([...hints, r.hint]);
                } catch (e) {
                  setErr((e as Error).message);
                }
              }}
            >
              Reveal hint {Math.min(hints.length + 1, 3)} / 3
            </Button>
            {!solution && (
              <Button
                className="spaced"
                variant="ghost"
                onClick={async () => {
                  if (
                    !window.confirm(
                      "Reveal the complete reference solution? Try your own approach first.",
                    )
                  )
                    return;
                  try {
                    setSolution(
                      await api(`/problems/${id}/solution`, "POST", {}),
                    );
                  } catch (e) {
                    setErr((e as Error).message);
                  }
                }}
              >
                Reveal reference solution
              </Button>
            )}
            {solution && (
              <div className="solution">
                <pre className="code-block">{solution.solution}</pre>
                <p className="small muted">{solution.explanation}</p>
                {solution.derivation?.length > 0 && (
                  <ol>
                    {solution.derivation.map((s: string) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ol>
                )}
                <p className="small spaced">
                  Time: {solution.time}
                  <br />
                  Space: {solution.space}
                </p>
              </div>
            )}
          </Card>
          <Card>
            <h3>Your attempts</h3>
            {p.attempts.length ? (
              p.attempts.map((a: any) => (
                <div className="history-item" key={a.id}>
                  <span>
                    {new Date(a.created_at).toLocaleString()}
                    <br />
                    <small>{a.hints_used} hints used</small>
                  </span>
                  <Badge tone={a.status === "passed" ? "green" : "orange"}>
                    {a.status}
                  </Badge>
                </div>
              ))
            ) : (
              <p className="muted small spaced">
                Your submissions and test results will appear here.
              </p>
            )}
          </Card>
        </div>
      </div>
    </>
  );
}
