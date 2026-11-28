import { useState } from "react";
import { NotebookPen, Plus, Save, Trash2 } from "lucide-react";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import {
  Button,
  Card,
  Empty,
  ErrorMessage,
  Loading,
  PageHeading,
} from "../components/ui";
export default function Notes() {
  const { data, error, reload } = useApi<any[]>("/notes");
  const [note, setNote] = useState<any>(null);
  const [err, setErr] = useState("");
  const [message, setMessage] = useState("");
  if (error) return <ErrorMessage message={error} />;
  if (!data) return <Loading />;
  return (
    <>
      <PageHeading
        eyebrow="A PLACE FOR WHAT YOU LEARN"
        title="Personal notes"
        description="Capture an insight. Explain a mistake. Leave a thought for your future self."
        action={
          <Button
            onClick={() => {
              setNote({
                id: crypto.randomUUID(),
                title: "Untitled note",
                content: "",
              });
              setMessage("");
            }}
          >
            <Plus size={14} /> New note
          </Button>
        }
      />
      <ErrorMessage message={err} />
      {message && (
        <div role="status" className="success">
          {message}
        </div>
      )}
      <div className="notes-layout">
        <Card>
          <div className="section-heading">
            <h3>Your notebook</h3>
            <NotebookPen size={17} />
          </div>
          {data.length ? (
            data.map((n) => (
              <button
                key={n.id}
                className={`note-link ${note?.id === n.id ? "active" : ""}`}
                onClick={() => {
                  setNote({ ...n });
                  setMessage("");
                }}
              >
                <strong>{n.title}</strong>
                <span>{new Date(n.updated_at).toLocaleDateString()}</span>
              </button>
            ))
          ) : (
            <Empty title="An empty page is a good beginning." />
          )}
        </Card>
        <Card>
          {note ? (
            <form
              onSubmit={async (e) => {
                e.preventDefault();
                try {
                  await api(`/notes/${note.id}`, "PUT", {
                    title: note.title,
                    content: note.content,
                  });
                  await reload();
                  setMessage("Note saved locally.");
                  setErr("");
                } catch (e) {
                  setErr((e as Error).message);
                }
              }}
            >
              <label>
                Title
                <input
                  required
                  maxLength={200}
                  value={note.title}
                  onChange={(e) => setNote({ ...note, title: e.target.value })}
                />
              </label>
              <label>
                Your thoughts
                <textarea
                  className="note-editor"
                  maxLength={100000}
                  value={note.content}
                  onChange={(e) =>
                    setNote({ ...note, content: e.target.value })
                  }
                  placeholder="What did you learn today?"
                />
              </label>
              <div className="button-row">
                <Button type="submit">
                  <Save size={14} /> Save note
                </Button>
                {data.some((n) => n.id === note.id) && (
                  <Button
                    type="button"
                    variant="ghost"
                    onClick={async () => {
                      if (!window.confirm("Delete this note?")) return;
                      try {
                        await api(`/notes/${note.id}`, "DELETE");
                        setNote(null);
                        await reload();
                      } catch (e) {
                        setErr((e as Error).message);
                      }
                    }}
                  >
                    <Trash2 size={14} /> Delete
                  </Button>
                )}
              </div>
            </form>
          ) : (
            <Empty title="Choose a note, or start a new one.">
              Write in your own words. That is where understanding begins.
            </Empty>
          )}
        </Card>
      </div>
    </>
  );
}
