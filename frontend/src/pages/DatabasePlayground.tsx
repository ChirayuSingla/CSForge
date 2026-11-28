import { lazy, Suspense, useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Database, Play, Plus, RotateCcw } from "lucide-react";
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
} from "../components/ui";
import { ContextBanner, contextBody } from "./Learning";
const CodeEditor = lazy(() => import("../modules/code-lab/Editor"));
const defaults: Record<string, string> = {
  sql: "SELECT l.name, a.topic, a.score\nFROM learners l JOIN attempts a ON a.learner_id=l.id\nORDER BY a.id;",
  mongodb: JSON.stringify(
    {
      operation: "find",
      collection: "learners",
      filter: {},
      projection: { name: 1, track: 1, _id: 0 },
      sort: { name: 1 },
    },
    null,
    2,
  ),
};

export default function DatabasePlayground() {
  const [params, setParams] = useSearchParams();
  const {
    data: workspaces,
    error,
    reload: reloadList,
  } = useApi<any[]>("/databases/workspaces");
  const { data: exercises } = useApi<any[]>("/databases/exercises");
  const [workspace, setWorkspace] = useState<any>(null);
  const [query, setQuery] = useState("");
  const [result, setResult] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [kind, setKind] = useState(params.get("kind") || "sql");
  const [name, setName] = useState("My query notebook");
  const [create, setCreate] = useState(false);
  const [reset, setReset] = useState(false);
  const [reference, setReference] = useState<any>(null);
  const selected = exercises?.find((e) => e.id === params.get("exercise"));
  const selectedRef = useRef(selected);
  selectedRef.current = selected;
  const identity = params.get("workspace");
  const started = useRef(Date.now());
  useEffect(() => {
    if (selected) setKind(selected.kind);
  }, [selected]);
  useEffect(() => {
    let active = true;
    setResult(null);
    setReference(null);
    setErr("");
    setWorkspace(null);
    if (identity)
      api(`/databases/workspaces/${identity}`)
        .then((w) => {
          if (active) {
            setWorkspace(w);
            const exercise = selectedRef.current;
            setQuery(
              exercise?.kind === w.kind
                ? typeof exercise.starter === "string"
                  ? exercise.starter
                  : JSON.stringify(exercise.starter, null, 2)
                : defaults[w.kind],
            );
          }
        })
        .catch((e) => {
          if (active) setErr(e.message);
        });
    return () => {
      active = false;
    };
  }, [identity]);
  useEffect(() => {
    started.current = Date.now();
    if (selected) {
      setQuery(
        typeof selected.starter === "string"
          ? selected.starter
          : JSON.stringify(selected.starter, null, 2),
      );
      setResult(null);
      setReference(null);
    }
  }, [selected, identity]);
  const fixture = selected && workspace?.kind === selected.kind;
  async function createWorkspace() {
    setBusy(true);
    setErr("");
    try {
      const w = await api("/databases/workspaces", "POST", { name, kind });
      await reloadList();
      const next = new URLSearchParams(params);
      next.set("workspace", w.id);
      if (selected && selected.kind !== w.kind) {
        next.delete("exercise");
        next.delete("unit_id");
      }
      setParams(next);
      setCreate(false);
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function run() {
    if (!workspace) return;
    setBusy(true);
    setErr("");
    setReference(null);
    try {
      const r = await api(
        `/databases/workspaces/${workspace.id}/query`,
        "POST",
        {
          ...contextBody(params),
          query,
          expected_revision: workspace.revision,
          elapsed_seconds: Math.min(
            14400,
            Math.floor((Date.now() - started.current) / 1000),
          ),
          ...(fixture
            ? {
                exercise_id: selected.id,
                unit_id: params.get("unit_id") || undefined,
              }
            : {}),
        },
      );
      setResult(r);
      setWorkspace(await api(`/databases/workspaces/${workspace.id}`));
      await reloadList();
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <PageHeading
        eyebrow="CODE LAB / DATABASES"
        title="Database playground"
        description="Query real SQLite tables and MongoDB documents. Save your dataset, trace a plan and test an idea."
        action={
          <Button onClick={() => setCreate(true)}>
            <Plus size={15} />
            New workspace
          </Button>
        }
      />
      <ContextBanner params={params} />
      <ErrorMessage message={error || err} />
      <div className="source-note">
        <Database size={18} />
        <p>
          Queries run inside isolated, temporary containers. Free queries save a
          bounded database snapshot locally. Graded exercises use a fresh sample
          dataset for each submission. SQL uses SQLite; MongoDB uses a real
          local replica set and structured JSON commands.
        </p>
      </div>
      <div className="database-layout">
        <aside>
          <Card>
            <h3>Your workspaces</h3>
            <div className="spaced">
              {workspaces?.map((w) => (
                <button
                  key={w.id}
                  disabled={busy}
                  className={`subject-link ${identity === w.id ? "active" : ""}`}
                  onClick={() => {
                    const p = new URLSearchParams(params);
                    p.set("workspace", w.id);
                    if (selected && selected.kind !== w.kind) {
                      p.delete("exercise");
                      p.delete("unit_id");
                    }
                    setParams(p);
                  }}
                >
                  <Database size={14} />
                  <span>{w.name}</span>
                  <Badge>{w.kind}</Badge>
                </button>
              ))}
              {workspaces?.length === 0 && (
                <p className="muted small">
                  Create a workspace to load the four learners and six attempts.
                </p>
              )}
            </div>
          </Card>
          <Card className="spaced">
            <h3>Practice a query</h3>
            <p className="muted small spaced">
              Each exercise states its exact result contract. Mutations are
              checked by reading the resulting database state.
            </p>
            <select
              aria-label="Database exercise"
              value={params.get("exercise") || ""}
              onChange={(e) => {
                const p = new URLSearchParams(params);
                e.target.value
                  ? p.set("exercise", e.target.value)
                  : p.delete("exercise");
                p.delete("unit_id");
                setParams(p);
              }}
            >
              <option value="">Free query · personal dataset</option>
              {exercises
                ?.filter((e) => !workspace || e.kind === workspace.kind)
                .map((e) => (
                  <option key={e.id} value={e.id}>
                    {e.title} ({e.kind})
                  </option>
                ))}
            </select>
            {selected && (
              <>
                <h3 className="spaced">{selected.title}</h3>
                <p className="small muted spaced">{selected.prompt}</p>
                <div className="tag-row spaced">
                  {selected.concepts.map((c: string) => (
                    <Badge key={c}>{c}</Badge>
                  ))}
                </div>
                {!fixture && (
                  <p className="coverage-gap">
                    Open or create a {selected.kind} workspace to attempt this
                    exercise.
                  </p>
                )}
              </>
            )}
            {params.get("unit_id") && (
              <Link
                className="inline-link spaced"
                to={`/learn/${params.get("unit_id")}`}
              >
                ← Return to lesson
              </Link>
            )}
          </Card>
          <Card className="spaced">
            <h3>Sample schema</h3>
            <p className="muted small spaced">
              learners: id / _id, name, track; MongoDB also embeds skills.
            </p>
            <p className="muted small spaced">
              attempts: id / _id, learner_id, topic, score, minutes.
            </p>
            <p className="muted small spaced">
              SQL supports SELECT, joins, grouped queries, CTEs, windows, views,
              indexes and transactions. MongoDB supports find, aggregate,
              inserts, updates, deletes, indexes, explain and transactions.
            </p>
          </Card>
        </aside>
        <div>
          {workspace ? (
            <>
              <Card>
                <div className="section-heading">
                  <div>
                    <Badge tone="green">
                      {workspace.kind === "sql" ? "SQLite" : "MongoDB"}
                    </Badge>
                    <h2 className="spaced">{workspace.name}</h2>
                  </div>
                  <span className="muted small">
                    Saved revision {workspace.revision}
                  </span>
                </div>
                <p className="small muted spaced">
                  {fixture
                    ? "Graded run · fresh sample data · personal snapshot preserved"
                    : "Free query · changes saved on success"}
                </p>
                <div className="database-editor">
                  <Suspense fallback={<Loading />}>
                    <CodeEditor
                      path={`database-${workspace.id}/${workspace.kind === "sql" ? "query.sql" : "query.json"}`}
                      language={workspace.kind === "sql" ? "sql" : "json"}
                      value={query}
                      onChange={setQuery}
                    />
                  </Suspense>
                </div>
                <div className="button-row spaced">
                  <Button
                    disabled={busy || !query.trim() || (!!selected && !fixture)}
                    onClick={run}
                  >
                    <Play size={14} />
                    {busy
                      ? "Running in isolation…"
                      : fixture
                        ? "Submit query"
                        : "Run and save"}
                  </Button>
                  <Button
                    variant="secondary"
                    disabled={busy}
                    onClick={() => {
                      setQuery(
                        fixture
                          ? typeof selected.starter === "string"
                            ? selected.starter
                            : JSON.stringify(selected.starter, null, 2)
                          : defaults[workspace.kind],
                      );
                    }}
                  >
                    Reset editor
                  </Button>
                  <Button
                    variant="ghost"
                    disabled={busy}
                    onClick={() => setReset(true)}
                  >
                    <RotateCcw size={13} />
                    Reset dataset
                  </Button>
                  <Button
                    variant="ghost"
                    disabled={busy}
                    onClick={async () => {
                      try {
                        setWorkspace(
                          await api(`/databases/workspaces/${identity}`),
                        );
                        setErr("");
                      } catch (e) {
                        setErr((e as Error).message);
                      }
                    }}
                  >
                    Reload saved state
                  </Button>
                </div>
                {workspace.kind === "mongodb" && (
                  <p className="muted small spaced">
                    Use JSON such as{" "}
                    {'{"operation":"find","collection":"learners","filter":{}}'}
                    . JavaScript and server-side scripting are disabled. A
                    transaction contains an operations array.
                  </p>
                )}
              </Card>
              {result && (
                <Card className="spaced">
                  <div className="section-heading">
                    <h3>{result.ok ? "Query result" : "Query error"}</h3>
                    <Badge
                      tone={
                        result.graded
                          ? result.passed
                            ? "green"
                            : "orange"
                          : result.ok
                            ? "green"
                            : "orange"
                      }
                    >
                      {result.graded
                        ? result.passed
                          ? "Exercise passed"
                          : "Review and retry"
                        : result.ok
                          ? "Saved"
                          : "Not saved"}
                    </Badge>
                  </div>
                  {result.error && <ErrorMessage message={result.error} />}
                  <p className="muted small spaced">
                    {result.engine}{" "}
                    {result.elapsed_ms != null
                      ? `· ${result.elapsed_ms} ms inside the database worker`
                      : ""}
                  </p>
                  {result.fixture && (
                    <p className="muted small spaced">{result.fixture}</p>
                  )}
                  {result.rows && (
                    <ResultRows rows={result.rows} columns={result.columns} />
                  )}
                  <p className="muted small spaced">{result.feedback}</p>
                  {result.truncated && (
                    <p className="coverage-gap">
                      Result truncated to 200 rows. Add a selective filter or
                      limit.
                    </p>
                  )}
                  {result.xp_awarded > 0 && (
                    <p className="accent spaced">+{result.xp_awarded} XP</p>
                  )}
                  {result.graded && (
                    <Button
                      variant="secondary"
                      className="spaced"
                      onClick={async () => {
                        try {
                          setReference(
                            await api(
                              `/databases/exercises/${selected.id}/solution`,
                              "POST",
                              {},
                            ),
                          );
                        } catch (e) {
                          setErr((e as Error).message);
                        }
                      }}
                    >
                      Read the reference solution
                    </Button>
                  )}
                  {reference && (
                    <>
                      <pre className="code-block">
                        {typeof reference.reference === "string"
                          ? reference.reference
                          : JSON.stringify(reference.reference, null, 2)}
                      </pre>
                      <p className="muted small spaced">
                        {reference.explanation}
                      </p>
                    </>
                  )}
                  {result.schema && (
                    <details className="spaced">
                      <summary>Database schema</summary>
                      <pre className="code-block">
                        {JSON.stringify(result.schema, null, 2)}
                      </pre>
                    </details>
                  )}
                </Card>
              )}
              <Card className="spaced">
                <h3>Saved query history</h3>
                {workspace.history?.length ? (
                  workspace.history.map((h: any) => (
                    <details className="spaced" key={h.id}>
                      <summary>
                        {new Date(h.created_at).toLocaleString()} ·{" "}
                        {h.exercise_id || "Free query"} ·{" "}
                        {h.result.ok ? "Executed" : "Error"}
                      </summary>
                      <pre className="code-block">{h.query}</pre>
                      <Button variant="ghost" onClick={() => setQuery(h.query)}>
                        Load in editor
                      </Button>
                    </details>
                  ))
                ) : (
                  <p className="muted small spaced">
                    Successful queries, mistakes and exercise submissions appear
                    here after a run.
                  </p>
                )}
              </Card>
            </>
          ) : (
            <Card className="empty">
              <Database size={32} />
              <h2>Start with a real dataset</h2>
              <p className="muted">
                Choose a saved workspace or create a {kind} workspace to begin.
              </p>
              <Button className="spaced" onClick={() => setCreate(true)}>
                Create workspace
              </Button>
            </Card>
          )}
        </div>
      </div>
      {create && (
        <Modal title="New database workspace" onClose={() => setCreate(false)}>
          <label className="form-label">
            Name
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              maxLength={100}
            />
          </label>
          <label className="form-label">
            Engine
            <select value={kind} onChange={(e) => setKind(e.target.value)}>
              <option value="sql">SQLite SQL</option>
              <option value="mongodb">MongoDB</option>
            </select>
          </label>
          <p className="muted small spaced">
            The first run loads the sample data. Free-query changes persist as a
            local snapshot. No host database port is opened.
          </p>
          <Button
            className="spaced"
            disabled={busy || !name.trim()}
            onClick={createWorkspace}
          >
            Create workspace
          </Button>
          <ErrorMessage message={err} />
        </Modal>
      )}
      {reset && (
        <Modal title="Reset the saved dataset?" onClose={() => setReset(false)}>
          <p className="muted spaced">
            This clears the current snapshot of {workspace.name}. The next run
            reloads the four learners and six attempts. Query history remains
            available.
          </p>
          <Button
            variant="danger"
            className="spaced"
            disabled={busy}
            onClick={async () => {
              setBusy(true);
              try {
                await api(`/databases/workspaces/${identity}/reset`, "POST", {
                  expected_revision: workspace.revision,
                });
                setWorkspace(await api(`/databases/workspaces/${identity}`));
                setResult(null);
                setReset(false);
              } catch (e) {
                setErr((e as Error).message);
              } finally {
                setBusy(false);
              }
            }}
          >
            Reset this dataset
          </Button>
        </Modal>
      )}
    </>
  );
}

function ResultRows({ rows, columns }: { rows: any[]; columns?: string[] }) {
  if (!rows.length) return <p className="muted spaced">No result rows.</p>;
  if (!columns)
    return (
      <pre className="code-block spaced">{JSON.stringify(rows, null, 2)}</pre>
    );
  return (
    <div className="result-table spaced">
      <table>
        <thead>
          <tr>
            {columns.map((c, i) => (
              <th key={i}>{c}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {r.map((v: any, j: number) => (
                <td key={j}>
                  {v === null ? <span className="muted">NULL</span> : String(v)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
