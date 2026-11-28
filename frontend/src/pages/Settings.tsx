import { useState } from "react";
import { useApi } from "../hooks/useApi";
import { api, download } from "../services/api";
import {
  Button,
  Card,
  Loading,
  ErrorMessage,
  PageHeading,
  Badge,
} from "../components/ui";
import { Save, Download, Upload, ShieldCheck } from "lucide-react";
export default function Settings() {
  const { data: s, error, setData } = useApi("/settings");
  const { data: provider } = useApi("/ai/status");
  const [message, setMessage] = useState("");
  const [err, setErr] = useState("");
  if (error) return <ErrorMessage message={error} />;
  if (!s) return <Loading />;
  const save = async () => {
    try {
      await api("/settings", "PUT", s);
      document.documentElement.dataset.theme = s.theme;
      window.dispatchEvent(new Event("csforge:settings-updated"));
      setMessage("Workspace preferences saved.");
      setErr("");
    } catch (e) {
      setErr((e as Error).message);
    }
  };
  return (
    <>
      <PageHeading
        eyebrow="MAKE IT YOURS"
        title="Workspace settings"
        description="Your goals, your tools, your pace."
      />
      <ErrorMessage message={err} />
      {message && (
        <div role="status" className="success">
          {message}
        </div>
      )}
      <div className="settings-grid">
        <Card>
          <h3>Personal preferences</h3>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void save();
            }}
          >
            <label>
              Your name
              <input
                required
                maxLength={60}
                value={s.name}
                onChange={(e) => setData({ ...s, name: e.target.value })}
              />
            </label>
            <div className="form-grid">
              <label>
                Daily XP goal
                <input
                  required
                  type="number"
                  min={10}
                  max={5000}
                  value={s.daily_xp_goal}
                  onChange={(e) =>
                    setData({ ...s, daily_xp_goal: +e.target.value })
                  }
                />
              </label>
              <label>
                Weekly problem goal
                <input
                  required
                  type="number"
                  min={1}
                  max={100}
                  value={s.weekly_problem_goal}
                  onChange={(e) =>
                    setData({ ...s, weekly_problem_goal: +e.target.value })
                  }
                />
              </label>
            </div>
            <label>
              Appearance
              <select
                value={s.theme}
                onChange={(e) => setData({ ...s, theme: e.target.value })}
              >
                <option value="dark">Dark · Forge</option>
                <option value="light">Light · Paper</option>
              </select>
            </label>
            <label>
              Timezone
              <input
                value={s.timezone}
                onChange={(e) => setData({ ...s, timezone: e.target.value })}
              />
            </label>
            <label className="check-label">
              <input
                type="checkbox"
                checked={s.hint_first}
                onChange={(e) =>
                  setData({ ...s, hint_first: e.target.checked })
                }
              />{" "}
              Hint First — keep full solutions behind an explicit reveal
            </label>
            <Button type="submit">
              <Save size={15} /> Save preferences
            </Button>
          </form>
        </Card>
        <div className="stack">
          <Card>
            <div className="section-heading">
              <h3>AI provider</h3>
              <Badge tone={provider?.enabled ? "green" : "neutral"}>
                {provider?.enabled ? "Enabled" : "Optional · off"}
              </Badge>
            </div>
            <p className="muted">
              Configure an OpenAI-compatible provider in your local{" "}
              <code>.env</code> file, then restart the backend. API keys stay on
              the server.
            </p>
            <pre className="code-block">
              CSFORGE_AI_ENABLED=true{"\n"}CSFORGE_AI_BASE_URL=…/v1{"\n"}
              CSFORGE_AI_MODEL=your-model{"\n"}CSFORGE_AI_API_KEY=your-key
            </pre>
            <p className="small muted">
              Enabled providers receive code or interview text only when you
              request AI assistance. A local compatible server can use an empty
              API key.
            </p>
            {provider && (
              <p className="small">
                Configured model: <code>{provider.model || "None"}</code>
              </p>
            )}
          </Card>
          <Card>
            <div className="section-heading">
              <h3>Your data, under your control</h3>
              <ShieldCheck size={18} className="accent" />
            </div>
            <p className="muted">
              Export a portable JSON backup of projects, assessments, notes,
              goals, and history. Backups contain your personal data.
            </p>
            <div className="button-row">
              <Button
                variant="secondary"
                onClick={async () => {
                  try {
                    download(await api("/backup"), "csforge-backup.json");
                  } catch (e) {
                    setErr((e as Error).message);
                  }
                }}
              >
                <Download size={15} /> Export backup
              </Button>
              <label className="button secondary file-button">
                <Upload size={15} /> Restore backup
                <input
                  hidden
                  type="file"
                  accept=".json"
                  onChange={async (e) => {
                    const f = e.target.files?.[0];
                    if (!f) return;
                    try {
                      if (f.size > 10_000_000)
                        throw new Error(
                          "Restore supports backup files up to 10 MB.",
                        );
                      const body = JSON.parse(await f.text());
                      const result = await api(
                        "/backup/validate",
                        "POST",
                        body,
                      );
                      if (
                        window.confirm(
                          `Validated ${result.records} records. Replace your current local data with this backup? Export a backup first if needed.`,
                        )
                      ) {
                        await api("/backup/restore", "POST", body);
                        setMessage(
                          "Backup restored. Reload the workspace to refresh all views.",
                        );
                      }
                    } catch (err) {
                      setErr((err as Error).message);
                    }
                    e.target.value = "";
                  }}
                />
              </label>
            </div>
          </Card>
        </div>
      </div>
    </>
  );
}
