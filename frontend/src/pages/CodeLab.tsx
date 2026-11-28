import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import {
  Plus,
  Play,
  Save,
  FileCode2,
  FolderOpen,
  Code2,
  ArrowRight,
  ChevronLeft,
  RefreshCw,
  ShieldCheck,
  Terminal,
  Trash2,
  Upload,
  GitCompareArrows,
  Undo2,
  History,
  MessageSquare,
  Sparkles,
  X,
  Check,
  Send,
  LoaderCircle,
} from "lucide-react";
import CodeEditor, { DiffEditor } from "../modules/code-lab/Editor";
import RichText from "../modules/learning/RichText";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { contextBody } from "./Learning";
import {
  Badge,
  Button,
  Card,
  Empty,
  ErrorMessage,
  Loading,
  Modal,
  PageHeading,
} from "../components/ui";

type File = { path: string; content: string };
const languageInfo: Record<
  string,
  { label: string; ext: string; monaco: string }
> = {
  c: { label: "C", ext: "c", monaco: "c" },
  cpp: { label: "C++", ext: "cpp", monaco: "cpp" },
  csharp: { label: "C#", ext: "cs", monaco: "csharp" },
  python: { label: "Python", ext: "py", monaco: "python" },
  java: { label: "Java", ext: "java", monaco: "java" },
};
export default function CodeLab() {
  const [params, setParams] = useSearchParams();
  const { data: projects, error, reload } = useApi<any[]>("/projects");
  const { data: runtimes, reload: refreshRuntimes } = useApi("/runtimes");
  const [create, setCreate] = useState(false);
  const [name, setName] = useState("My first project");
  const [lang, setLang] = useState("python");
  const [err, setErr] = useState("");
  const projectId = params.get("project");
  if (projectId)
    return (
      <LabWorkspace
        key={projectId}
        projectId={projectId}
        problemId={params.get("problem")}
        interviewId={params.get("interview")}
        onBack={() => {
          setParams({});
          void reload();
        }}
      />
    );
  return (
    <>
      <PageHeading
        eyebrow="THINK. BUILD. ITERATE."
        title="Code Lab"
        description="A local home for your ideas, experiments, and better code."
        action={
          <Button onClick={() => setCreate(true)}>
            <Plus size={15} /> New project
          </Button>
        }
      />
      <ErrorMessage message={error || err} />
      <div className="runtime-banner">
        <ShieldCheck size={20} />
        <div>
          <strong>Isolated execution, by design</strong>
          <p>{runtimes?.message || "Checking container runtimes…"}</p>
        </div>
        <Button
          variant="secondary"
          onClick={async () => {
            try {
              await api("/runtimes?refresh=true");
              await refreshRuntimes();
            } catch (e) {
              setErr((e as Error).message);
            }
          }}
        >
          <RefreshCw size={14} /> Refresh
        </Button>
      </div>
      <div className="language-grid">
        {Object.entries(languageInfo).map(([id, l]) => {
          const runtime = runtimes?.languages.find((r: any) => r.id === id);
          return (
            <button
              className={`card language-card ${lang === id ? "selected" : ""}`}
              key={id}
              onClick={() => {
                setLang(id);
                setCreate(true);
              }}
            >
              <span className={`language-mark language-${id}`}>
                {l.label === "Python" ? "Py" : l.label}
              </span>
              <h3>{l.label}</h3>
              <p>{runtime?.standard || "Local workspace"}</p>
              <Badge tone={runtime?.available ? "green" : "neutral"}>
                {runtime?.available ? "Runner ready" : "Editor ready"}
              </Badge>
            </button>
          );
        })}
      </div>
      <div className="language-learning-links">
        {Object.entries(languageInfo).map(([id, l]) => (
          <Button key={id} asChild variant="secondary">
            <Link to={`/academy?subject=language-${id}`}>Learn {l.label}</Link>
          </Button>
        ))}
        <Button asChild variant="secondary">
          <Link to="/databases">SQL & MongoDB playgrounds</Link>
        </Button>
      </div>
      <div className="section-heading">
        <div>
          <h2>Your projects</h2>
          <p className="small muted">Saved locally. Ready when you are.</p>
        </div>
        <Badge>{projects?.length || 0} projects</Badge>
      </div>
      {!projects ? (
        <Loading />
      ) : !projects.length ? (
        <Card>
          <Empty title="Your next idea starts with a blank file.">
            <Button onClick={() => setCreate(true)}>
              <Plus size={14} /> Create a project
            </Button>
          </Empty>
        </Card>
      ) : (
        <div className="project-grid">
          {projects.map((p) => (
            <Card key={p.id} className="project-card">
              <div className="section-heading">
                <FolderOpen size={23} className="accent" />
                <Badge>{languageInfo[p.language].label}</Badge>
              </div>
              <h3>{p.name}</h3>
              <p className="small muted">
                Edited {new Date(p.updated_at).toLocaleDateString()}
              </p>
              <div className="section-heading">
                <Button
                  variant="secondary"
                  onClick={() => setParams({ project: p.id })}
                >
                  Open workspace <ArrowRight size={14} />
                </Button>
                <Button
                  variant="ghost"
                  aria-label={`Delete project ${p.name}`}
                  onClick={async () => {
                    if (
                      !window.confirm(
                        `Delete ${p.name} and its code history? Export a backup in Settings first if needed.`,
                      )
                    )
                      return;
                    try {
                      await api(`/projects/${p.id}`, "DELETE");
                      await reload();
                    } catch (e) {
                      setErr((e as Error).message);
                    }
                  }}
                >
                  <Trash2 size={15} />
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}
      {create && (
        <Modal title="Create a project" onClose={() => setCreate(false)}>
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              try {
                const p = await api("/projects", "POST", {
                  name,
                  language: lang,
                });
                setCreate(false);
                setParams({ project: p.id });
              } catch (e) {
                setErr((e as Error).message);
              }
            }}
          >
            <label>
              Project name
              <input
                required
                maxLength={100}
                value={name}
                onChange={(e) => setName(e.target.value)}
              />
            </label>
            <label>
              Language
              <select value={lang} onChange={(e) => setLang(e.target.value)}>
                {Object.entries(languageInfo).map(([id, l]) => (
                  <option key={id} value={id}>
                    {l.label}
                  </option>
                ))}
              </select>
            </label>
            <p className="muted small">
              Includes a starter file. Editing and static Python review work
              without Docker.
            </p>
            <Button type="submit">
              <Code2 size={15} /> Create workspace
            </Button>
          </form>
        </Modal>
      )}
    </>
  );
}

function editedSource(source: string, edits: any[]): string {
  const offset = (p: any) => {
    const lines = source.split("\n");
    return (
      lines.slice(0, p.row - 1).reduce((n, l) => n + l.length + 1, 0) +
      p.column -
      1
    );
  };
  let result = source;
  for (const edit of [...edits].sort(
    (a, b) => offset(b.location) - offset(a.location),
  ))
    result =
      result.slice(0, offset(edit.location)) +
      edit.content +
      result.slice(offset(edit.end_location));
  return result;
}

function LabWorkspace({
  projectId,
  problemId,
  interviewId,
  onBack,
}: {
  projectId: string;
  problemId: string | null;
  interviewId: string | null;
  onBack: () => void;
}) {
  const [learningParams] = useSearchParams();
  const { data: project, error } = useApi(`/projects/${projectId}`);
  const [files, setFiles] = useState<File[]>([]);
  const [active, setActive] = useState("");
  const [saved, setSaved] = useState("");
  const [name, setName] = useState("");
  const [busy, setBusy] = useState("");
  const [err, setErr] = useState("");
  const [notice, setNotice] = useState("");
  const [panel, setPanel] = useState("review");
  const [review, setReview] = useState<any>(null);
  const [selected, setSelected] = useState<any>(null);
  const [rejected, setRejected] = useState<string[]>([]);
  const [compare, setCompare] = useState(false);
  const [undo, setUndo] = useState<File[] | null>(null);
  const [tests, setTests] = useState<
    Array<{ stdin: string; expected: string | null }>
  >([{ stdin: "", expected: null }]);
  const [result, setResult] = useState<any>(null);
  const [problem, setProblem] = useState<any>(null);
  const [hint, setHint] = useState<string[]>([]);
  const [history, setHistory] = useState<any[] | null>(null);
  const [mode, setMode] = useState("teacher");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [targetLanguage, setTargetLanguage] = useState("python");
  const [standard, setStandard] = useState("default");
  useEffect(() => {
    if (project) {
      const initial = project.files.map((f: File) => ({
        path: f.path,
        content: f.content,
      }));
      setFiles(initial);
      setSaved(JSON.stringify(initial));
      setName(project.name);
      setActive(initial[0]?.path || "");
    }
  }, [project]);
  useEffect(() => {
    if (problemId)
      api(`/problems/${problemId}`)
        .then((p) => {
          setProblem(p);
          setPanel("problem");
          setTests(
            p.data.examples.map((t: any) => ({
              stdin: t.stdin,
              expected: t.expected,
            })),
          );
        })
        .catch((e) => setErr(e.message));
  }, [problemId]);
  const dirty = JSON.stringify(files) !== saved;
  useEffect(() => {
    const listener = (e: BeforeUnloadEvent) => {
      if (dirty) {
        e.preventDefault();
        e.returnValue = "";
      }
    };
    window.addEventListener("beforeunload", listener);
    return () => window.removeEventListener("beforeunload", listener);
  }, [dirty]);
  const action = async (label: string, fn: () => Promise<void>) => {
    setBusy(label);
    setErr("");
    setNotice("");
    try {
      await fn();
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy("");
    }
  };
  const save = async () => {
    await api(`/projects/${projectId}`, "PUT", { name, files });
    setSaved(JSON.stringify(files));
    setNotice(
      "Project saved locally. Previous files are preserved in history.",
    );
  };
  const current = files.find((f) => f.path === active);
  const findings = (review?.findings || []).filter(
    (f: any) => !rejected.includes(f.id),
  );
  const sourceFor = (f: any) =>
    review?.original_files.find((file: File) => file.path === f.file)
      ?.content || "";
  const proposed = (f: any) =>
    f.suggested_code ?? editedSource(sourceFor(f), f.edits || []);
  const hasSuggestion = (f: any) =>
    Boolean(
      (f?.suggested_code !== undefined && f?.suggested_code !== null) ||
        f?.edits?.length,
    );
  const apply = (list: any[]) => {
    const next = files.map((f) => ({ ...f }));
    for (const file of next) {
      const matching = list.filter((f) => f.file === file.path);
      if (!matching.length) continue;
      if (file.content !== sourceFor(matching[0]))
        throw new Error(
          "Code changed since this review. Review again before applying a suggestion.",
        );
      if (matching.length === 1) file.content = proposed(matching[0]);
      else {
        if (matching.some((f) => f.suggested_code != null))
          throw new Error(
            "Apply AI file replacements individually so you can review each proposal.",
          );
        const edits = matching.flatMap((f) => f.edits || []);
        const sorted = [...edits].sort(
          (a, b) =>
            a.location.row - b.location.row ||
            a.location.column - b.location.column,
        );
        for (let i = 1; i < sorted.length; i++) {
          const end = sorted[i - 1].end_location,
            start = sorted[i].location;
          if (
            end.row > start.row ||
            (end.row === start.row && end.column > start.column)
          )
            throw new Error(
              "Some fixes overlap. Apply one suggestion, then review again.",
            );
        }
        file.content = editedSource(file.content, edits);
      }
    }
    setUndo(files);
    setFiles(next);
    setCompare(false);
    setReview(null);
    setSelected(null);
    setNotice(
      "Suggestion applied to your editor buffer. Test it, then save when ready.",
    );
  };
  if (error) return <ErrorMessage message={error} />;
  if (!project || !files.length) return <Loading />;
  const lang = languageInfo[project.language];
  return (
    <div className="lab-page">
      <div className="lab-title">
        <div className="flex-row">
          <Button
            variant="ghost"
            aria-label="Back to projects"
            onClick={() => {
              if (
                !dirty ||
                window.confirm("Leave this project with unsaved changes?")
              )
                onBack();
            }}
          >
            <ChevronLeft size={18} />
          </Button>
          <div>
            <div className="eyebrow">CODE LAB / {lang.label.toUpperCase()}</div>
            <h2>
              {name}{" "}
              {dirty && (
                <span className="unsaved-dot" title="Unsaved changes">
                  ●
                </span>
              )}
            </h2>
          </div>
        </div>
        <div className="button-row">
          <Button
            variant="secondary"
            disabled={!!busy}
            onClick={() => action("Saving", save)}
          >
            <Save size={14} /> Save
          </Button>
          <Button
            variant="secondary"
            disabled={!!busy}
            onClick={() =>
              action("Reviewing", async () => {
                const r = await api(`/projects/${projectId}/review`, "POST", {
                  files,
                  use_ai: false,
                });
                setReview(r);
                setSelected(r.findings[0] || null);
                setRejected([]);
                setPanel("review");
              })
            }
          >
            <ShieldCheck size={14} /> Review
          </Button>
          <Button
            disabled={!!busy}
            onClick={() =>
              action("Running", async () => {
                setResult(
                  await api(`/projects/${projectId}/run`, "POST", {
                    files,
                    tests: tests.map((t) => ({
                      stdin: t.stdin,
                      expected: t.expected,
                    })),
                    standard,
                    checker: problem?.data.checker || "exact",
                  }),
                );
              })
            }
          >
            {busy === "Running" ? (
              <LoaderCircle size={14} className="spin" />
            ) : (
              <Play size={14} />
            )}{" "}
            Run code
          </Button>
          {problem && (
            <Button
              disabled={!!busy}
              onClick={() =>
                action("Submitting", async () => {
                  await save();
                  setResult(
                    await api(
                      interviewId
                        ? `/interviews/${interviewId}/submit`
                        : `/problems/${problemId}/submit`,
                      "POST",
                      {
                        project_id: projectId,
                        ...contextBody(learningParams),
                        session_id: learningParams.get("session") || undefined,
                      },
                    ),
                  );
                })
              }
            >
              <Send size={14} /> Submit
            </Button>
          )}
        </div>
      </div>
      <ErrorMessage message={err} />
      {notice && (
        <div className="success" role="status">
          {notice}
        </div>
      )}
      {busy && (
        <div className="working-indicator">
          <LoaderCircle size={13} className="spin" /> {busy}…
        </div>
      )}
      <div className="ide">
        <div className="file-explorer">
          <div className="explorer-title">
            EXPLORER
            <Button
              variant="ghost"
              aria-label="New file"
              onClick={() => {
                const path = window.prompt(
                  "File name (relative path)",
                  `helper.${lang.ext}`,
                );
                if (
                  path &&
                  !files.some(
                    (f) => f.path.toLowerCase() === path.toLowerCase(),
                  )
                ) {
                  setFiles([...files, { path, content: "" }]);
                  setActive(path);
                }
              }}
            >
              <Plus size={14} />
            </Button>
          </div>
          <div className="explorer-project">
            <FolderOpen size={13} />
            {name}
          </div>
          {files.map((f) => (
            <div
              className={`file-row ${active === f.path ? "active" : ""}`}
              key={f.path}
            >
              <button
                onClick={() => {
                  setActive(f.path);
                  setCompare(false);
                }}
              >
                <FileCode2 size={13} />
                <span>{f.path}</span>
              </button>
              <button
                aria-label={`Rename ${f.path}`}
                title="Rename file"
                onClick={() => {
                  const path = window.prompt("New file name", f.path);
                  if (
                    path &&
                    !files.some(
                      (x) =>
                        x !== f && x.path.toLowerCase() === path.toLowerCase(),
                    )
                  ) {
                    setFiles(files.map((x) => (x === f ? { ...f, path } : x)));
                    if (active === f.path) setActive(path);
                  }
                }}
              >
                ↗
              </button>
              <button
                aria-label={`Delete file ${f.path}`}
                onClick={() => {
                  if (
                    files.length > 1 &&
                    window.confirm(
                      `Remove ${f.path}? Save a version first to keep it in history.`,
                    )
                  ) {
                    const next = files.filter((x) => x.path !== f.path);
                    setFiles(next);
                    if (active === f.path) setActive(next[0].path);
                  }
                }}
              >
                <X size={11} />
              </button>
            </div>
          ))}
          <label className="import-files">
            <Upload size={13} /> Import files
            <input
              type="file"
              multiple
              accept=".py,.c,.cpp,.h,.hpp,.java,.cs,.txt,.md,.json"
              hidden
              onChange={async (e) => {
                try {
                  const selected = Array.from(e.target.files || []);
                  if (
                    selected.some((f) => f.size > 300000) ||
                    selected.length + files.length > 30
                  )
                    throw new Error("Maximum 30 files, each up to 300 KB.");
                  const imports = await Promise.all(
                    selected.map(async (f) => ({
                      path: f.name,
                      content: await f.text(),
                    })),
                  );
                  setFiles([
                    ...files.filter(
                      (f) =>
                        !imports.some(
                          (i) => i.path.toLowerCase() === f.path.toLowerCase(),
                        ),
                    ),
                    ...imports,
                  ]);
                } catch (err) {
                  setErr((err as Error).message);
                }
                e.target.value = "";
              }}
            />
          </label>
          <Button
            variant="ghost"
            onClick={() =>
              action("Loading history", async () =>
                setHistory(await api(`/projects/${projectId}/history`)),
              )
            }
          >
            <History size={13} /> Code history
          </Button>
        </div>
        <div className="editor-column">
          <div className="editor-tabs">
            <span>
              <FileCode2 size={13} />
              {active}
              {dirty && <i />}
            </span>
            <div className="button-row">
              {project.language === "python" && (
                <Button
                  variant="ghost"
                  disabled={!!busy}
                  onClick={() =>
                    action("Formatting", async () => {
                      const response = await api(
                        `/projects/${projectId}/format`,
                        "POST",
                        { files },
                      );
                      setUndo(files);
                      setFiles(response.files);
                      setReview(null);
                      setNotice(
                        "Python formatting applied to the editor buffer. Save when ready.",
                      );
                    })
                  }
                >
                  Format
                </Button>
              )}
              {undo && (
                <Button
                  variant="ghost"
                  title="Undo last applied suggestion"
                  onClick={() => {
                    setFiles(undo);
                    setUndo(null);
                  }}
                >
                  <Undo2 size={14} />
                </Button>
              )}
              {project.language === "cpp" && (
                <select
                  aria-label="C++ standard"
                  value={standard}
                  onChange={(e) => setStandard(e.target.value)}
                >
                  <option value="default">C++20</option>
                  <option value="c++17">C++17</option>
                </select>
              )}
              <Badge>{lang.label}</Badge>
            </div>
          </div>
          <div className="editor-pane">
            {compare && selected ? (
              <>
                <div className="diff-labels">
                  <span>ORIGINAL</span>
                  <span>PROPOSED · UNVERIFIED</span>
                </div>
                <DiffEditor
                  height="calc(100% - 26px)"
                  language={lang.monaco}
                  theme={
                    document.documentElement.dataset.theme === "light"
                      ? "vs"
                      : "vs-dark"
                  }
                  original={sourceFor(selected)}
                  modified={proposed(selected)}
                  options={{
                    readOnly: true,
                    renderSideBySide: true,
                    useInlineViewWhenSpaceIsLimited: false,
                    minimap: { enabled: false },
                    fontSize: 12,
                    automaticLayout: true,
                  }}
                />
              </>
            ) : (
              current && (
                <CodeEditor
                  path={`${projectId}/${active}`}
                  language={lang.monaco}
                  value={current.content}
                  onChange={(content) =>
                    setFiles(
                      files.map((f) =>
                        f.path === active ? { ...f, content } : f,
                      ),
                    )
                  }
                  findings={findings.filter((f: any) => f.file === active)}
                  onFinding={(f) => {
                    setSelected(f);
                    setPanel("review");
                  }}
                />
              )
            )}
          </div>
          <div className="terminal-panel">
            <div className="section-heading">
              <h3>
                <Terminal size={14} /> Input & execution
              </h3>
              <Button
                variant="ghost"
                onClick={() =>
                  setTests([...tests, { stdin: "", expected: null }])
                }
                disabled={tests.length >= 10}
              >
                <Plus size={13} /> Test case
              </Button>
            </div>
            <div className="test-inputs">
              {tests.map((t, index) => (
                <div className="test-input" key={index}>
                  <label>
                    Case {index + 1} · stdin
                    <textarea
                      value={t.stdin}
                      onChange={(e) =>
                        setTests(
                          tests.map((t, i) =>
                            i === index ? { ...t, stdin: e.target.value } : t,
                          ),
                        )
                      }
                      placeholder="Program input"
                    />
                  </label>
                  <div>
                    <label className="check-label small">
                      <input
                        type="checkbox"
                        checked={t.expected !== null}
                        aria-label={`Check expected output for case ${index + 1}`}
                        onChange={(e) =>
                          setTests(
                            tests.map((item, i) =>
                              i === index
                                ? {
                                    ...item,
                                    expected: e.target.checked ? "" : null,
                                  }
                                : item,
                            ),
                          )
                        }
                      />
                      Check expected output
                    </label>
                    <textarea
                      aria-label={`Expected output for case ${index + 1}`}
                      value={t.expected ?? ""}
                      disabled={t.expected === null}
                      onChange={(e) =>
                        setTests(
                          tests.map((t, i) =>
                            i === index
                              ? { ...t, expected: e.target.value }
                              : t,
                          ),
                        )
                      }
                      placeholder="Output to compare"
                    />
                  </div>
                  {tests.length > 1 && (
                    <Button
                      variant="ghost"
                      aria-label={`Remove case ${index + 1}`}
                      onClick={() =>
                        setTests(tests.filter((_, i) => i !== index))
                      }
                    >
                      <X size={12} />
                    </Button>
                  )}
                </div>
              ))}
            </div>
            {result && <RunResults result={result} />}
          </div>
        </div>
        <aside className="review-panel">
          <div className="panel-tabs">
            {["review", ...(problem ? ["problem"] : []), "assistant"].map(
              (p) => (
                <button
                  className={panel === p ? "active" : ""}
                  onClick={() => setPanel(p)}
                  key={p}
                >
                  {p === "review" ? (
                    <ShieldCheck size={13} />
                  ) : p === "assistant" ? (
                    <MessageSquare size={13} />
                  ) : (
                    <Code2 size={13} />
                  )}{" "}
                  {p}
                </button>
              ),
            )}
          </div>
          {panel === "review" ? (
            <div className="panel-content">
              {!review ? (
                <Empty title="A second pair of eyes.">
                  Run a static review for line-specific Python findings, or
                  request an optional AI review.
                  <Button
                    variant="secondary"
                    disabled={!!busy}
                    onClick={() =>
                      action("AI reviewing", async () => {
                        const r = await api(
                          `/projects/${projectId}/review`,
                          "POST",
                          { files, use_ai: true },
                        );
                        setReview(r);
                        setSelected(r.findings[0] || null);
                        setPanel("review");
                      })
                    }
                  >
                    <Sparkles size={13} /> AI review
                  </Button>
                </Empty>
              ) : (
                <>
                  <p className="muted small">{review.summary}</p>
                  {findings.filter((f: any) => f.edits?.length).length > 0 && (
                    <Button
                      className="spaced"
                      variant="secondary"
                      onClick={() => {
                        try {
                          apply(findings.filter((f: any) => f.edits?.length));
                        } catch (e) {
                          setErr((e as Error).message);
                        }
                      }}
                    >
                      Apply all safe fixes
                    </Button>
                  )}
                  <div className="finding-list">
                    {findings.map((f: any) => (
                      <button
                        className={`finding-card ${selected?.id === f.id ? "selected" : ""} category-${f.category}`}
                        key={f.id}
                        onClick={() => {
                          setSelected(f);
                          setActive(f.file);
                          setCompare(false);
                        }}
                      >
                        <div className="flex-row">
                          <Badge
                            tone={
                              f.category === "bug"
                                ? "red"
                                : f.category === "security"
                                  ? "purple"
                                  : f.category === "performance"
                                    ? "orange"
                                    : "blue"
                            }
                          >
                            {f.category}
                          </Badge>
                          <span>
                            {f.file}:{f.line}
                          </span>
                        </div>
                        <strong>{f.title}</strong>
                        <small>
                          {f.certainty} · {f.source}
                        </small>
                      </button>
                    ))}
                  </div>
                  {selected && !rejected.includes(selected.id) && (
                    <div className="finding-detail">
                      <h3>{selected.title}</h3>
                      <p>{selected.explanation}</p>
                      <h4>Why it matters</h4>
                      <p>{selected.why}</p>
                      <h4>Recommended change</h4>
                      <p>{selected.recommendation}</p>
                      <h4>Expected impact</h4>
                      <p>{selected.impact}</p>
                      <p className="small muted">Concept: {selected.concept}</p>
                      <div className="button-row">
                        {hasSuggestion(selected) && (
                          <>
                            <Button
                              variant="secondary"
                              onClick={() => {
                                setActive(selected.file);
                                setCompare(!compare);
                              }}
                            >
                              <GitCompareArrows size={13} /> Compare
                            </Button>
                            <Button
                              onClick={() => {
                                try {
                                  apply([selected]);
                                } catch (e) {
                                  setErr((e as Error).message);
                                }
                              }}
                            >
                              <Check size={13} /> Apply
                            </Button>
                          </>
                        )}
                        <Button
                          variant="ghost"
                          onClick={() => {
                            setRejected([...rejected, selected.id]);
                            setSelected(null);
                            setCompare(false);
                          }}
                        >
                          Dismiss
                        </Button>
                      </div>
                    </div>
                  )}
                  <div className="complexity-card">
                    <h3>Complexity notes</h3>
                    <p>
                      Time: <code>{review.complexity.time}</code>
                      <br />
                      Space: <code>{review.complexity.space}</code>
                    </p>
                    <p>{review.complexity.explanation}</p>
                    <Badge>{review.complexity.confidence}</Badge>
                  </div>
                  <p className="muted small">{review.verification}</p>
                  {hasSuggestion(selected) && (
                    <Button
                      variant="secondary"
                      disabled={!!busy}
                      onClick={() =>
                        action("Comparing", async () => {
                          const proposedFiles = review.original_files.map(
                            (f: File) =>
                              f.path === selected.file
                                ? { ...f, content: proposed(selected) }
                                : f,
                          );
                          const comparison = await api(
                            `/projects/${projectId}/compare`,
                            "POST",
                            {
                              original: review.original_files,
                              proposed: proposedFiles,
                              standard,
                              checker: problem?.data.checker || "exact",
                              tests: tests.map((t) => ({
                                ...t,
                                expected: t.expected,
                              })),
                            },
                          );
                          setResult(comparison);
                        })
                      }
                    >
                      <Play size={13} /> Test both versions
                    </Button>
                  )}
                </>
              )}
            </div>
          ) : panel === "problem" && problem ? (
            <div className="panel-content">
              <Badge tone="green">
                {problem.difficulty} · {problem.data.source}
              </Badge>
              <h3 className="spaced">{problem.title}</h3>
              <RichText>{problem.data.description}</RichText>
              <h4>Input & output</h4>
              <p className="small muted">{problem.data.contract}</p>
              <h4>Constraints</h4>
              <RichText>{problem.data.constraints}</RichText>
              {hint.map((h, i) => (
                <div key={i} className="hint">
                  <strong>Hint {i + 1}</strong>
                  <p>{h}</p>
                </div>
              ))}
              <Button
                variant="secondary"
                disabled={hint.length >= 3 || !!busy}
                onClick={() =>
                  action("Loading hint", async () => {
                    const r = await api(`/problems/${problemId}/hint`, "POST", {
                      level: hint.length + 1,
                      session_id: learningParams.get("session") || undefined,
                    });
                    setHint([...hint, r.hint]);
                  })
                }
              >
                Reveal next hint ({hint.length}/3)
              </Button>
              <p className="small muted spaced">
                Submit checks server-held tests. Passing examples alone does not
                mark a problem solved.
              </p>
              {interviewId && (
                <Link className="text-link" to="/interviews">
                  Return to timed session <ArrowRight size={13} />
                </Link>
              )}
            </div>
          ) : (
            <div className="panel-content">
              <h3>Think it through</h3>
              <p className="muted small spaced">
                Optional AI assistance. Requests send this project's code to
                your configured provider.
              </p>
              <label>
                Learning mode
                <select value={mode} onChange={(e) => setMode(e.target.value)}>
                  {[
                    "teacher",
                    "reviewer",
                    "interviewer",
                    "socratic",
                    "translate",
                  ].map((m) => (
                    <option key={m} value={m}>
                      {m}
                    </option>
                  ))}
                </select>
              </label>
              {mode === "translate" && (
                <label className="spaced">
                  Translate to
                  <select
                    value={targetLanguage}
                    onChange={(e) => setTargetLanguage(e.target.value)}
                  >
                    {Object.entries(languageInfo).map(([id, l]) => (
                      <option key={id} value={id}>
                        {l.label}
                      </option>
                    ))}
                  </select>
                </label>
              )}
              <textarea
                className="spaced"
                aria-label="Ask the assistant"
                placeholder="Ask about your approach, a concept, or an edge case…"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
              />
              <Button
                disabled={!!busy || !question.trim()}
                onClick={() =>
                  action("Asking AI", async () => {
                    const r = await api(
                      `/projects/${projectId}/assist`,
                      "POST",
                      {
                        files,
                        mode,
                        question,
                        target_language: targetLanguage,
                      },
                    );
                    setAnswer(r.response);
                  })
                }
              >
                <Sparkles size={13} /> Ask assistant
              </Button>
              {answer && <pre className="assistant-answer">{answer}</pre>}
            </div>
          )}
        </aside>
      </div>
      <div className="ide-status">
        <span>
          <span className="status-dot" /> Local project · {files.length} files
        </span>
        <span>
          UTF-8 <span className="subtle">|</span> {lang.label}{" "}
          <span className="subtle">|</span> Container execution only
        </span>
      </div>
      {history && (
        <Modal title="Saved code history" onClose={() => setHistory(null)}>
          {history.length ? (
            history.map((v) => (
              <div className="history-item" key={v.id}>
                <span>
                  {new Date(v.created_at).toLocaleString()} · {v.reason}
                </span>
                <Button
                  variant="secondary"
                  onClick={() => {
                    setUndo(files);
                    setFiles(
                      v.files.map((f: File) => ({
                        path: f.path,
                        content: f.content,
                      })),
                    );
                    setActive(v.files[0].path);
                    setHistory(null);
                    setNotice(
                      "Version restored to your buffer. Save to persist this change.",
                    );
                  }}
                >
                  Restore to editor
                </Button>
              </div>
            ))
          ) : (
            <Empty title="Save a project to create its first snapshot." />
          )}
        </Modal>
      )}
    </div>
  );
}
export function RunResults({ result }: { result: any }) {
  if (result.comparison)
    return (
      <>
        <p className="small muted spaced">{result.explanation}</p>
        {result.regression_detected && (
          <Badge tone="red">Regression detected</Badge>
        )}
        <div className="run-comparison">
          {["original", "optimized"].map((key) => (
            <div key={key}>
              <h4>{key === "original" ? "Original" : "Proposed"}</h4>
              <RunResults result={result.comparison[key]} />
            </div>
          ))}
        </div>
      </>
    );
  return (
    <div className="run-results">
      <Badge tone={result.passed ? "green" : "red"}>
        {result.status === "expired"
          ? "Time expired"
          : result.passed
            ? "Passed"
            : "Not passed"}
      </Badge>
      {result.compilation && (
        <details open={result.compilation.exit_code !== 0}>
          <summary>
            Compiler output · {result.compilation.elapsed_ms} ms
          </summary>
          <pre>
            {result.compilation.stdout}
            {result.compilation.stderr}
          </pre>
        </details>
      )}
      {result.tests?.map((test: any, i: number) => (
        <details key={i} open>
          <summary>
            <span className={test.passed ? "accent" : "error-text"}>
              {test.passed ? "✓" : "×"} Case {i + 1}
            </span>{" "}
            · {test.elapsed_ms} ms {test.timed_out ? "· timed out" : ""}
            {test.output_truncated ? "· output truncated" : ""}
          </summary>
          <pre>
            {test.stdout || "(no output)"}
            {test.stderr && `\n${test.stderr}`}
          </pre>
        </details>
      ))}
      {result.error && <ErrorMessage message={result.error} />}
      <p className="small muted">{result.measurement}</p>
      {result.xp_awarded > 0 && (
        <p className="accent small">+{result.xp_awarded} XP · progress saved</p>
      )}
    </div>
  );
}
