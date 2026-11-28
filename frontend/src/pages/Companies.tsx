import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import {
  ArrowRight,
  ArrowUpRight,
  Building2,
  Check,
  GitCompareArrows,
  Plus,
  Target,
  Pencil,
  CalendarPlus,
  ExternalLink,
} from "lucide-react";
import { api } from "../services/api";
import { useApi } from "../hooks/useApi";
import {
  Badge,
  Button,
  Card,
  Empty,
  ErrorMessage,
  Loading,
  Modal,
  PageHeading,
  Progress,
} from "../components/ui";
export default function Companies() {
  const { data: companies, error, reload } = useApi<any[]>("/companies");
  const { data: academy } = useApi("/learning/catalog");
  const [params, setParams] = useSearchParams();
  const [selected, setSelected] = useState<string[]>([]);
  const [compare, setCompare] = useState(false);
  const [targetOnly, setTargetOnly] = useState(false);
  const [form, setForm] = useState<any>(null);
  const [editId, setEditId] = useState<string | null>(null);
  const [err, setErr] = useState("");
  const [message, setMessage] = useState("");
  if (error) return <ErrorMessage message={error} />;
  if (!companies) return <Loading />;
  const active = companies.find((c) => c.id === params.get("company"));
  const mutate = async (fn: () => Promise<any>) => {
    try {
      await fn();
      await reload();
      setErr("");
    } catch (e) {
      setErr((e as Error).message);
    }
  };
  const edit = (c?: any) => {
    setEditId(c?.id || null);
    setForm(
      c
        ? {
            name: c.name,
            role: c.data.role,
            source: c.data.source || "",
            source_date: c.data.source_date || "",
            reliability: c.data.reliability,
            requirements: c.data.requirements,
            rounds: c.data.rounds,
            notes: c.data.notes,
            priorities: c.data.priorities,
          }
        : {
            name: "",
            role: "Software engineering",
            source: "",
            source_date: "",
            reliability: "Preparation template · no verified hiring claims",
            requirements: "Not verified for a specific role.",
            rounds: "Not verified.",
            notes: "",
            priorities: ["big-o", "arrays", "hashing", "binary-search"],
          },
    );
  };
  return (
    <>
      <PageHeading
        eyebrow="PREPARE WITH PURPOSE"
        title="Company Intelligence"
        description="Turn a target role into a practical, personal preparation plan."
        action={
          <Button onClick={() => edit()}>
            <Plus size={14} /> Add company
          </Button>
        }
      />
      <ErrorMessage message={err} />
      {message && (
        <div className="success" role="status">
          {message}
        </div>
      )}
      <div className="source-note">
        <Building2 size={18} />
        <p>
          Company workspaces start as{" "}
          <strong>personal preparation templates</strong>. Hiring criteria,
          interview rounds, and company question associations are not invented.
          Attach official role sources or label your own reports.
        </p>
      </div>
      <div className="company-toolbar">
        <div className="tabs compact">
          <button
            className={!targetOnly ? "active" : ""}
            onClick={() => setTargetOnly(false)}
          >
            All companies <Badge>{companies.length}</Badge>
          </button>
          <button
            className={targetOnly ? "active" : ""}
            onClick={() => setTargetOnly(true)}
          >
            My targets{" "}
            <Badge>{companies.filter((c) => c.targeted).length}</Badge>
          </button>
        </div>
        <Button
          variant="secondary"
          disabled={selected.length < 2}
          onClick={() => setCompare(true)}
        >
          <GitCompareArrows size={14} /> Compare ({selected.length}/3)
        </Button>
      </div>
      <div className="company-grid">
        {companies
          .filter((c) => !targetOnly || c.targeted)
          .map((c) => (
            <Card
              key={c.id}
              className={`company-card ${active?.id === c.id ? "selected" : ""}`}
            >
              <div className="section-heading">
                <button
                  className="company-logo"
                  onClick={() => setParams({ company: c.id })}
                >
                  {c.name.slice(0, 1)}
                </button>
                <div className="flex-row">
                  <input
                    type="checkbox"
                    aria-label={`Compare ${c.name}`}
                    checked={selected.includes(c.id)}
                    onChange={(e) =>
                      setSelected(
                        e.target.checked
                          ? [...selected, c.id].slice(-3)
                          : selected.filter((id) => id !== c.id),
                      )
                    }
                  />
                  <Button
                    variant="ghost"
                    aria-label={`${c.targeted ? "Remove" : "Add"} ${c.name} as a target`}
                    onClick={() =>
                      mutate(() =>
                        api(`/companies/${c.id}/target`, "PATCH", {
                          targeted: !c.targeted,
                        }),
                      )
                    }
                  >
                    <Target size={16} className={c.targeted ? "accent" : ""} />
                  </Button>
                </div>
              </div>
              <button
                className="company-name"
                onClick={() => setParams({ company: c.id })}
              >
                {c.name}
                {c.targeted && <Check size={13} className="accent" />}
              </button>
              <p className="muted small">{c.data.role}</p>
              <div className="company-readiness">
                <span>Personal plan coverage</span>
                <strong>{c.readiness}%</strong>
              </div>
              <Progress value={c.readiness} />
              <div className="company-card-foot">
                <span>
                  {c.assessed}/{c.data.priorities.length} topics assessed
                </span>
                <button onClick={() => setParams({ company: c.id })}>
                  View plan <ArrowUpRight size={13} />
                </button>
              </div>
            </Card>
          ))}
      </div>
      {targetOnly && !companies.some((c) => c.targeted) && (
        <Empty title="Choose a company to give your preparation a direction.">
          Use the target icon to add a company to your list.
        </Empty>
      )}
      {active && (
        <Modal
          title={`${active.name} · your preparation plan`}
          onClose={() => setParams({})}
        >
          <div className="company-profile">
            <Badge tone="orange">{active.data.reliability}</Badge>
            <p className="muted small spaced">{active.data.overview}</p>
            <div className="section-heading spaced">
              <h3>Role & source</h3>
              <Button variant="ghost" onClick={() => edit(active)}>
                <Pencil size={13} /> Edit profile
              </Button>
            </div>
            <p>{active.data.role}</p>
            {active.data.source ? (
              <a
                className="text-link spaced"
                href={active.data.source}
                target="_blank"
                rel="noreferrer"
              >
                View provided source <ExternalLink size={13} />
              </a>
            ) : (
              <p className="muted small spaced">
                No role-specific source attached.
              </p>
            )}
            <p className="small muted">
              Source date: {active.data.source_date || "Not recorded"} ·
              Independent verification: not performed
            </p>
            <h4>Requirements</h4>
            <p className="small muted">{active.data.requirements}</p>
            <h4>Selection process</h4>
            <p className="small muted">{active.data.rounds}</p>
            {active.data.notes && (
              <>
                <h4>Your notes</h4>
                <p className="small muted whitespace">{active.data.notes}</p>
              </>
            )}
            <div className="readiness-explanation">
              <strong>{active.readiness}% personal plan coverage</strong>
              <Progress value={active.readiness} />
              <p>{active.score_explanation}</p>
            </div>
            <h3>Your next steps</h3>
            <p className="muted small spaced">{active.data.priority_basis}</p>
            {active.roadmap.map((t: any, i: number) => (
              <div className="roadmap-row" key={t.id}>
                <span className="roadmap-number">{i + 1}</span>
                <div>
                  <Link
                    to={`/academy/${t.id}?company_id=${encodeURIComponent(active.id)}&role=${encodeURIComponent(active.data.role)}`}
                  >
                    {t.title} <ArrowRight size={12} />
                  </Link>
                  <p>
                    {t.score === null
                      ? "Not assessed"
                      : `${t.score}% proficiency`}
                  </p>
                  {t.problems.map((p: any) => (
                    <Link
                      key={p.id}
                      className="roadmap-problem"
                      to={`/practice/${p.id}?company_id=${encodeURIComponent(active.id)}&role=${encodeURIComponent(active.data.role)}`}
                    >
                      Practice: {p.title}
                    </Link>
                  ))}
                </div>
              </div>
            ))}
            <Button
              className="spaced"
              onClick={() =>
                mutate(async () => {
                  const r = await api(
                    `/companies/${active.id}/plan`,
                    "POST",
                    {},
                  );
                  setMessage(
                    `${r.scheduled} study blocks scheduled for ${active.name}. ${r.message}`,
                  );
                })
              }
            >
              <CalendarPlus size={14} /> Schedule this roadmap
            </Button>
            <Button asChild variant="secondary" className="spaced">
              <Link to="/interviews">
                Practice an interview <ArrowRight size={14} />
              </Link>
            </Button>
          </div>
        </Modal>
      )}
      {compare && (
        <Modal
          title="Compare your preparation plans"
          onClose={() => setCompare(false)}
        >
          <p className="small muted">
            Compare the evidence and study topics in your personal profiles. No
            interview difficulty or frequency statistics are inferred.
          </p>
          <div className="table-scroll spaced">
            <table className="comparison-table">
              <thead>
                <tr>
                  <th>Plan detail</th>
                  {selected.map((id) => (
                    <th key={id}>{companies.find((c) => c.id === id)?.name}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {[
                  { label: "Role", value: (c: any) => c.data.role },
                  {
                    label: "Plan coverage",
                    value: (c: any) => `${c.readiness}%`,
                  },
                  {
                    label: "Topics assessed",
                    value: (c: any) =>
                      `${c.assessed}/${c.data.priorities.length}`,
                  },
                  {
                    label: "Source status",
                    value: (c: any) => c.data.reliability,
                  },
                  {
                    label: "Selection process",
                    value: (c: any) => c.data.rounds,
                  },
                  {
                    label: "Requirements",
                    value: (c: any) => c.data.requirements,
                  },
                  {
                    label: "Preparation priorities",
                    value: (c: any) =>
                      c.roadmap.map((t: any) => t.title).join(", "),
                  },
                ].map((row) => (
                  <tr key={row.label}>
                    <th>{row.label}</th>
                    {selected.map((id) => (
                      <td key={id}>
                        {row.value(companies.find((c) => c.id === id))}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Modal>
      )}
      {form && (
        <Modal
          title={
            editId ? "Edit your company profile" : "Add a company workspace"
          }
          onClose={() => setForm(null)}
        >
          <ErrorMessage message={err} />
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void mutate(async () => {
                await api(
                  editId ? `/companies/${editId}` : "/companies",
                  editId ? "PUT" : "POST",
                  {
                    ...form,
                    source: form.source || null,
                    source_date: form.source_date || null,
                  },
                );
                setForm(null);
              });
            }}
          >
            <label>
              Company name
              <input
                required
                maxLength={100}
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </label>
            <label>
              Target role
              <input
                maxLength={200}
                value={form.role}
                onChange={(e) => setForm({ ...form, role: e.target.value })}
              />
            </label>
            <label>
              Source URL
              <input
                type="url"
                value={form.source}
                onChange={(e) => setForm({ ...form, source: e.target.value })}
                placeholder="Official job posting or labeled report"
              />
            </label>
            <label>
              Source date
              <input
                type="date"
                value={form.source_date}
                onChange={(e) =>
                  setForm({ ...form, source_date: e.target.value })
                }
              />
            </label>
            <label>
              Reliability label
              <select
                value={form.reliability}
                onChange={(e) =>
                  setForm({ ...form, reliability: e.target.value })
                }
              >
                {[
                  "Preparation template · no verified hiring claims",
                  "User-provided official reference · not independently verified",
                  "User-reported experience · anecdotal",
                ].map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </label>
            <label>
              Role requirements
              <textarea
                maxLength={8000}
                value={form.requirements}
                onChange={(e) =>
                  setForm({ ...form, requirements: e.target.value })
                }
              />
            </label>
            <label>
              Selection process
              <textarea
                maxLength={8000}
                value={form.rounds}
                onChange={(e) => setForm({ ...form, rounds: e.target.value })}
              />
            </label>
            <label>
              Your notes
              <textarea
                maxLength={20000}
                value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
              />
            </label>
            <fieldset>
              <legend>Personal preparation topics</legend>
              <div className="topic-checkboxes">
                {academy?.topics.map((t: any) => (
                  <label key={t.id} className="check-label">
                    <input
                      type="checkbox"
                      checked={form.priorities.includes(t.id)}
                      onChange={(e) =>
                        setForm({
                          ...form,
                          priorities: e.target.checked
                            ? [...form.priorities, t.id]
                            : form.priorities.filter(
                                (id: string) => id !== t.id,
                              ),
                        })
                      }
                    />
                    {t.title} ·{" "}
                    {
                      academy.subjects.find((s: any) => s.id === t.subject_id)
                        ?.title
                    }
                  </label>
                ))}
              </div>
            </fieldset>
            <Button type="submit" disabled={!form.priorities.length}>
              Save company profile <Check size={14} />
            </Button>
          </form>
        </Modal>
      )}
    </>
  );
}
