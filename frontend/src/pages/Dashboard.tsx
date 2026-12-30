import { useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowUpRight,
  ArrowRight,
  Flame,
  Zap,
  Check,
  Plus,
  Target,
  Code2,
  BookOpen,
  ChevronRight,
  CalendarDays,
  Trash2,
  Trophy,
  Activity,
} from "lucide-react";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import {
  Button,
  Card,
  Badge,
  Progress,
  Empty,
  Loading,
  ErrorMessage,
  Modal,
} from "../components/ui";
export default function Dashboard() {
  const { data: d, error, reload } = useApi("/dashboard");
  const { data: settings } = useApi("/settings");
  const [taskOpen, setTaskOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [minutes, setMinutes] = useState(25);
  const [actionError, setActionError] = useState("");
  const mutate = async (fn: () => Promise<any>) => {
    try {
      await fn();
      await reload();
      setActionError("");
    } catch (e) {
      setActionError((e as Error).message);
    }
  };
  if (error) return <ErrorMessage message={error} />;
  if (!d) return <Loading />;
  const dailyGoal = settings?.daily_xp_goal || 80;
  const review = d.revisions[0];
  const next = d.recommendations[0];
  const completedBlocks = d.planner.filter(
    (task: { completed: boolean }) => task.completed,
  ).length;
  const max = Math.max(...d.weekly.map((w: any) => w.xp), dailyGoal);
  return (
    <>
      <PageTop date={d.today} />
      <ErrorMessage message={actionError} />
      <section className="study-focus" aria-label="Next study session">
        <div>
          <div className="eyebrow">
            {review ? "DUE FOR REVIEW" : "SUGGESTED TASK"}
          </div>
          <h2>{review ? review.title : next.title}</h2>
          <p>
            {review
              ? `Last result ${review.last_score}%. This review follows a ${review.interval_days}-day interval.`
              : next.reason}
          </p>
          <div className="button-row">
            <Button asChild>
              <Link to={review ? `/academy/${review.topic_id}` : next.href}>
                {review
                  ? "Review topic"
                  : next.href === "/practice"
                    ? "Choose problem"
                    : "Open topic"}{" "}
                <ArrowRight size={15} />
              </Link>
            </Button>
            <Link className="text-link" to="/lab">
              Open Code Lab <ArrowUpRight size={14} />
            </Link>
          </div>
        </div>
        <div className="study-queue">
          <div className="eyebrow">TODAY</div>
          {d.planner.length ? (
            <a href="#planner">
              <span>Study blocks completed</span>
              <strong>
                {completedBlocks} / {d.planner.length}
              </strong>
            </a>
          ) : (
            <a href="#planner">
              Plan a study block <ArrowRight size={15} />
            </a>
          )}
          {review ? (
            <a href="#reviews">
              <span>Topics due for review</span>
              <strong>{d.revisions.length}</strong>
            </a>
          ) : (
            <p>No reviews due today.</p>
          )}
        </div>
      </section>
      <div className="stat-grid">
        {[
          {
            label: "Learning XP",
            value: d.xp,
            icon: Zap,
            detail: `Level ${d.level} · ${250 - (d.xp % 250)} XP to next level`,
            tone: "lime",
          },
          {
            label: "Problems solved",
            value: d.solved,
            icon: Code2,
            detail: `${d.attempted} attempted · current versions`,
            tone: "blue",
          },
          {
            label: "Topics passed",
            value: d.lessons_completed,
            icon: BookOpen,
            detail: "At least one score of 80% or higher",
            tone: "purple",
          },
          {
            label: "Current streak",
            value: `${d.streak} ${d.streak === 1 ? "day" : "days"}`,
            icon: Flame,
            detail: "Earn learning XP to keep it going",
            tone: "orange",
          },
        ].map((s) => (
          <Card key={s.label} className="stat-card">
            <div className="stat-top">
              <span>{s.label}</span>
              <div className={`stat-icon ${s.tone}`}>
                <s.icon size={17} />
              </div>
            </div>
            <div className="stat-value">{s.value}</div>
            <p>{s.detail}</p>
          </Card>
        ))}
      </div>
      <div className="dashboard-columns">
        <div className="dashboard-primary">
          <Card>
            <div className="section-heading">
              <div>
                <h3>Learning activity</h3>
                <p className="muted small">
                  Daily XP from assessments and verified exercises.
                </p>
              </div>
              <Badge>Last 7 days</Badge>
            </div>
            <div className="chart-summary">
              <strong>
                {d.weekly.reduce((s: number, w: any) => s + w.xp, 0)}{" "}
                <span>XP earned</span>
              </strong>
              <span className="chart-key">
                <i /> Learning XP
              </span>
            </div>
            <div className="bar-chart">
              <div className="chart-grid">
                <span>{max}</span>
                <span>{Math.round(max / 2)}</span>
                <span>0</span>
              </div>
              {d.weekly.map((w: any) => (
                <div
                  className={`chart-column ${w.date === d.today ? "today" : ""}`}
                  key={w.date}
                >
                  <div className="bar-space">
                    <div
                      className="bar"
                      style={{
                        height: `${(w.xp / max) * 100}%`,
                        minHeight: w.xp ? 4 : 2,
                      }}
                      title={`${w.date}: ${w.xp} XP`}
                    >
                      {w.xp > 0 && <span>{w.xp}</span>}
                    </div>
                  </div>
                  <span>
                    {new Date(`${w.date}T12:00:00`).toLocaleDateString("en", {
                      weekday: "short",
                    })}
                  </span>
                </div>
              ))}
            </div>
            <div className="chart-foot">
              <span>
                <span className="status-dot" /> Progress comes from completed
                assessments and passed tests.
              </span>
              <Link to="/academy">
                Explore lessons <ArrowRight size={13} />
              </Link>
            </div>
          </Card>
          <Card>
            <div className="section-heading">
              <div>
                <h3>Your learning paths</h3>
                <p className="muted small">
                  Each topic score averages up to three recent assessments.
                </p>
              </div>
              <Link className="text-link small" to="/academy">
                View academy <ArrowUpRight size={14} />
              </Link>
            </div>
            <div className="path-list">
              {[
                {
                  title: "Data Structures & Algorithms",
                  caption: "Foundations → interview patterns",
                  to: "/academy?subject=dsa",
                  icon: Code2,
                  color: "lime",
                  key: "dsa",
                },
                {
                  title: "Operating systems",
                  caption: "Processes, memory and scheduling",
                  to: "/academy?subject=os",
                  icon: BookOpen,
                  color: "blue",
                  key: "os",
                },
                {
                  title: "Company plans",
                  caption: "Preparation topics and practice problems",
                  to: "/companies",
                  icon: Target,
                  color: "purple",
                  key: "companies",
                },
              ].map((p) => {
                const scores = d.proficiency.filter(
                  (topic: { subject_id: string }) => topic.subject_id === p.key,
                );
                const value = scores.length
                  ? Math.round(
                      scores.reduce((s: number, t: any) => s + t.score, 0) /
                        scores.length,
                    )
                  : 0;
                return (
                  <Link className="path-row" to={p.to} key={p.title}>
                    <div className={`path-icon ${p.color}`}>
                      <p.icon size={20} />
                    </div>
                    <div className="path-info">
                      <strong>{p.title}</strong>
                      <p>{p.caption}</p>
                    </div>
                    <div className="path-progress">
                      <span>
                        {p.key === "companies"
                          ? `${d.targets.length} targets`
                          : scores.length
                            ? `${value}% assessed proficiency`
                            : "Unassessed"}
                      </span>
                      {p.key !== "companies" && <Progress value={value} />}
                    </div>
                    <ChevronRight size={17} />
                  </Link>
                );
              })}
            </div>
          </Card>
          <Card>
            <div className="section-heading">
              <h3>Recent activity</h3>
              <Badge>{d.project_count} projects</Badge>
            </div>
            {d.recent.length ? (
              <div className="activity-list">
                {d.recent.map((a: any) => (
                  <div className="activity-row" key={a.id}>
                    <div className="activity-icon">
                      <Activity size={15} />
                    </div>
                    <div>
                      <strong>{a.title}</strong>
                      <p>{new Date(a.created_at).toLocaleString()}</p>
                    </div>
                    {a.xp > 0 && <Badge tone="green">+{a.xp} XP</Badge>}
                  </div>
                ))}
              </div>
            ) : (
              <Empty title="No activity yet">
                Activity appears here after your first assessment or project.
              </Empty>
            )}
          </Card>
        </div>
        <div className="dashboard-secondary">
          <Card className="daily-goal">
            <div className="section-heading">
              <h3>Today's focus</h3>
              <Target size={18} className="accent" />
            </div>
            <div className="goal-circle">
              <svg viewBox="0 0 120 120">
                <circle className="goal-track" cx="60" cy="60" r="50" />
                <circle
                  className="goal-fill"
                  cx="60"
                  cy="60"
                  r="50"
                  strokeDasharray={`${Math.min(1, d.daily_xp / dailyGoal) * 314} 314`}
                />
              </svg>
              <div>
                <strong>
                  {d.daily_xp}
                  <small>/{dailyGoal}</small>
                </strong>
                <span>DAILY XP</span>
              </div>
            </div>
            <p>
              {d.daily_xp >= dailyGoal
                ? "Daily XP goal reached."
                : `${dailyGoal - d.daily_xp} XP remaining today.`}
            </p>
            <Link className="text-link small" to="/settings">
              Adjust your goals <ArrowUpRight size={13} />
            </Link>
            <div className="weekly-target">
              <span>Problems solved in 7 days</span>
              <strong>
                {d.weekly_solved || 0} / {settings?.weekly_problem_goal || 5}
              </strong>
              <Progress
                value={
                  ((d.weekly_solved || 0) /
                    (settings?.weekly_problem_goal || 5)) *
                  100
                }
              />
            </div>
          </Card>
          <Card>
            <div className="section-heading">
              <h3 id="planner">Study planner</h3>
              <Button
                variant="ghost"
                aria-label="Add study task"
                onClick={() => setTaskOpen(true)}
              >
                <Plus size={17} />
              </Button>
            </div>
            <div className="planner-list">
              {d.planner.map((task: any) => (
                <div className="planner-task" key={task.id}>
                  <button
                    aria-label={`Mark ${task.title} ${task.completed ? "incomplete" : "complete"}`}
                    className={`checkbox ${task.completed ? "checked" : ""}`}
                    onClick={() =>
                      mutate(() =>
                        api(`/planner/${task.id}`, "PATCH", {
                          completed: !task.completed,
                        }),
                      )
                    }
                  >
                    {task.completed && <Check size={12} />}
                  </button>
                  <div className={task.completed ? "done" : ""}>
                    <strong>{task.title}</strong>
                    <p>{task.minutes} min study block</p>
                  </div>
                  <Button
                    variant="ghost"
                    aria-label={`Delete ${task.title}`}
                    onClick={() =>
                      mutate(() => api(`/planner/${task.id}`, "DELETE"))
                    }
                  >
                    <Trash2 size={13} />
                  </Button>
                </div>
              ))}
              {!d.planner.length && (
                <p className="muted small planner-empty">
                  No study blocks scheduled for today.
                </p>
              )}
            </div>
            <button className="add-task" onClick={() => setTaskOpen(true)}>
              <Plus size={14} /> Add a study block
            </button>
          </Card>
          {review && next.href !== `/academy/${review.topic_id}` && (
            <Card>
              <h3>{next.title}</h3>
              <p className="muted small">{next.reason}</p>
              <Link className="text-link" to={next.href}>
                {next.href === "/practice" ? "Choose problem" : "Open topic"}{" "}
                <ArrowRight size={15} />
              </Link>
            </Card>
          )}
          {d.revisions.length > 0 && (
            <Card>
              <div className="section-heading">
                <h3 id="reviews">Due for revision</h3>
                <Badge tone="orange">{d.revisions.length}</Badge>
              </div>
              {d.revisions.map((r: any) => (
                <Link
                  className="revision-row"
                  to={`/academy/${r.topic_id}`}
                  key={r.topic_id}
                >
                  {r.title}
                  <ArrowRight size={14} />
                </Link>
              ))}
            </Card>
          )}
          <div className="achievement-strip">
            <Trophy size={18} />
            <div>
              <strong>
                {d.achievements.filter((a: any) => a.unlocked).length} /{" "}
                {d.achievements.length} milestones
              </strong>
            </div>
            <Link to="/academy" aria-label="View academy milestones">
              <ArrowUpRight size={17} />
            </Link>
          </div>
        </div>
      </div>
      {taskOpen && (
        <Modal title="Plan a study block" onClose={() => setTaskOpen(false)}>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void mutate(async () => {
                await api("/planner", "POST", {
                  title,
                  date: d.today,
                  minutes,
                });
                setTaskOpen(false);
                setTitle("");
              });
            }}
          >
            <label>
              What will you work on?
              <input
                required
                maxLength={200}
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Practice binary search"
              />
            </label>
            <label>
              Minutes
              <input
                type="number"
                min={5}
                max={240}
                value={minutes}
                onChange={(e) => setMinutes(+e.target.value)}
              />
            </label>
            <Button type="submit">
              Add study block <Plus size={15} />
            </Button>
          </form>
        </Modal>
      )}
    </>
  );
}
function PageTop({ date }: { date: string }) {
  return (
    <div className="page-heading">
      <div>
        <h1>Study desk</h1>
      </div>
      <div className="date-pill">
        <CalendarDays size={15} />
        {new Date(`${date}T12:00:00`).toLocaleDateString("en", {
          weekday: "short",
          month: "short",
          day: "numeric",
          year: "numeric",
        })}
      </div>
    </div>
  );
}
