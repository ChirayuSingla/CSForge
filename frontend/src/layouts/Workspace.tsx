import { useEffect, useState } from "react";
import {
  useNavigate,
  NavLink,
  Outlet,
  Link,
  useLocation,
} from "react-router-dom";
import {
  LayoutDashboard,
  Code2,
  BookOpen,
  Database,
  SquareCode,
  Building2,
  Mic,
  Settings,
  Search,
  ChevronRight,
  PanelLeftClose,
  PanelLeftOpen,
  NotebookPen,
} from "lucide-react";
import { api } from "../services/api";
import { useApi } from "../hooks/useApi";
import { Button, Modal, Badge } from "../components/ui";

const links = [
  { to: "/", name: "Dashboard", icon: LayoutDashboard },
  { to: "/lab", name: "Code Lab", icon: Code2 },
  { to: "/academy", name: "Learning Academy", icon: BookOpen },
  { to: "/databases", name: "Database Playground", icon: Database },
  { to: "/practice", name: "LeetCode Practice", icon: SquareCode },
  { to: "/companies", name: "Company Intelligence", icon: Building2 },
  { to: "/interviews", name: "Interview Arena", icon: Mic },
];
export default function Workspace() {
  const [collapsed, setCollapsed] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const location = useLocation();
  const { data: settings, reload: reloadSettings } = useApi("/settings");
  useEffect(() => {
    const listener = () => void reloadSettings();
    window.addEventListener("csforge:settings-updated", listener);
    return () =>
      window.removeEventListener("csforge:settings-updated", listener);
  }, [reloadSettings]);
  useEffect(() => {
    document.documentElement.dataset.theme = settings?.theme || "dark";
  }, [settings]);
  useEffect(() => {
    setSearchOpen(false);
  }, [location]);
  useEffect(() => {
    const listener = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key === "k") {
        e.preventDefault();
        setSearchOpen((v) => !v);
      }
      if (e.key === "Escape") setSearchOpen(false);
    };
    window.addEventListener("keydown", listener);
    return () => window.removeEventListener("keydown", listener);
  }, []);
  const current = links.find((l) =>
    l.to === "/"
      ? location.pathname === "/"
      : location.pathname.startsWith(l.to),
  );
  return (
    <div className={`workspace ${collapsed ? "collapsed" : ""}`}>
      <aside className="sidebar">
        <Link to="/" className="brand">
          <div className="brand-icon">
            <Code2 size={23} />
          </div>
          <span>
            CSForge<span className="brand-dot">.</span>
          </span>
        </Link>
        <div className="workspace-label">
          <span className="status-dot" /> LOCAL WORKSPACE
        </div>
        <nav>
          {links.map(({ to, name, icon: Icon }) => (
            <NavLink
              end={to === "/"}
              aria-label={name}
              to={to}
              key={to}
              className={({ isActive }) =>
                `nav-item ${isActive ? "active" : ""}`
              }
            >
              <Icon size={18} />
              <span>{name}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <NavLink aria-label="Personal notes" className="nav-item" to="/notes">
            <NotebookPen size={18} />
            <span>Personal notes</span>
          </NavLink>
          <NavLink aria-label="Settings" className="nav-item" to="/settings">
            <Settings size={18} />
            <span>Settings</span>
          </NavLink>
          <div className="user-row">
            <div className="avatar">
              {(settings?.name || "L").slice(0, 2).toUpperCase()}
            </div>
            <div>
              <strong>{settings?.name || "Learner"}</strong>
              <small>Personal workspace</small>
            </div>
          </div>
        </div>
      </aside>
      <div className="main-shell">
        <header className="topbar">
          <div className="breadcrumb">
            <Button
              variant="ghost"
              aria-label="Toggle sidebar"
              onClick={() => setCollapsed(!collapsed)}
            >
              {collapsed ? (
                <PanelLeftOpen size={18} />
              ) : (
                <PanelLeftClose size={18} />
              )}
            </Button>
            <span>Workspace</span>
            <ChevronRight size={13} />
            <strong>
              {current?.name ||
                (location.pathname.startsWith("/learn/")
                  ? "Learning Academy"
                  : location.pathname === "/notes"
                    ? "Personal notes"
                    : "Settings")}
            </strong>
          </div>
          <div className="topbar-right">
            <button
              className="search-trigger"
              aria-label="Search workspace"
              onClick={() => setSearchOpen(true)}
            >
              <Search size={16} />
              <span>Search workspace…</span>
              <kbd>Ctrl K</kbd>
            </button>
          </div>
        </header>
        <main>
          <Outlet />
        </main>
      </div>
      {searchOpen && <WorkspaceSearch onClose={() => setSearchOpen(false)} />}
    </div>
  );
}

type SearchResult = { id: string; title: string; href: string; kind: string };

function WorkspaceSearch({ onClose }: { onClose: () => void }) {
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [matches, setMatches] = useState<SearchResult[] | null>(null);
  const [error, setError] = useState("");
  const term = query.trim();
  const ready = Array.from(term).length >= 2;
  useEffect(() => {
    if (!ready) return;
    const controller = new AbortController();
    const timer = window.setTimeout(async () => {
      try {
        const rows = await api<SearchResult[]>(
          `/search?q=${encodeURIComponent(term)}`,
          "GET",
          undefined,
          controller.signal,
        );
        if (!controller.signal.aborted) setMatches(rows);
      } catch (e) {
        if (!controller.signal.aborted) setError((e as Error).message);
      }
    }, 200);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [term, ready]);
  return (
    <Modal title="Search workspace" onClose={onClose}>
      <input
        data-initial-focus
        type="search"
        aria-label="Search lessons, problems, companies and projects"
        placeholder="Lessons, problems, companies, projects"
        value={query}
        onChange={(e) => {
          const value = e.target.value;
          if (value.trim() !== term) {
            setMatches(null);
            setError("");
          }
          setQuery(value);
        }}
        onKeyDown={(e) => {
          if (
            e.key === "Enter" &&
            matches?.length &&
            !e.nativeEvent.isComposing
          ) {
            onClose();
            navigate(matches[0].href);
          }
        }}
      />
      <div className="search-results">
        <p className="muted" role="status">
          {!ready
            ? "Enter at least two characters."
            : error ||
              (!matches
                ? "Searching..."
                : matches.length
                  ? `${matches.length} matches. Enter opens the first`
                  : "No matches. Try another title.")}
        </p>
        {matches?.map((r) => (
          <Link key={`${r.kind}-${r.id}`} to={r.href} onClick={onClose}>
            <span>{r.title}</span>
            <Badge>{r.kind}</Badge>
          </Link>
        ))}
      </div>
    </Modal>
  );
}
