import { useEffect, useState } from "react";
import { NavLink, Outlet, Link, useLocation } from "react-router-dom";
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
  Command,
  PanelLeftClose,
  PanelLeftOpen,
  NotebookPen,
  ArrowUpRight,
  WifiOff,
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
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<any[]>([]);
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
  useEffect(() => {
    let active = true;
    const timer = setTimeout(() => {
      api<any[]>(`/search?q=${encodeURIComponent(query)}`)
        .then((d) => {
          if (active) setResults(d);
        })
        .catch(() => setResults([]));
    }, 200);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [query]);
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
          <span className="status-dot" /> PERSONAL WORKSPACE
        </div>
        <div className="nav-caption">WORKSPACE</div>
        <nav>
          {links.map(({ to, name, icon: Icon }) => (
            <NavLink
              end={to === "/"}
              to={to}
              key={to}
              className={({ isActive }) =>
                `nav-item ${isActive ? "active" : ""}`
              }
            >
              <Icon size={18} />
              <span>{name}</span>
              {to === "/" && <span className="nav-key">01</span>}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="local-card">
            <div className="flex-row">
              <WifiOff size={16} />
              <strong>Built for your focus</strong>
            </div>
            <p>
              Your progress lives here.
              <br />
              Local storage. Your pace.
            </p>
            <Link to="/settings">
              Workspace settings <ArrowUpRight size={13} />
            </Link>
          </div>
          <NavLink className="nav-item" to="/notes">
            <NotebookPen size={18} />
            <span>Personal notes</span>
          </NavLink>
          <NavLink className="nav-item" to="/settings">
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
            <Badge tone="green">LOCAL</Badge>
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
              onClick={() => setSearchOpen(true)}
            >
              <Search size={16} />
              <span>Search anything…</span>
              <kbd>
                <Command size={10} /> K
              </kbd>
            </button>
            <span className="local-indicator">
              <span className="status-dot" /> Local workspace
            </span>
          </div>
        </header>
        <main>
          <Outlet />
        </main>
        <footer>
          <span>
            CSForge <span className="subtle">/</span> Make progress, one concept
            at a time.
          </span>
          <span>
            LEARN <ChevronRight size={10} /> PRACTICE <ChevronRight size={10} />{" "}
            GROW
          </span>
        </footer>
      </div>
      {searchOpen && (
        <Modal
          title="Search your workspace"
          onClose={() => setSearchOpen(false)}
        >
          <input
            autoFocus
            placeholder="Lessons, problems, companies, projects…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <div className="search-results">
            {results.map((r) => (
              <Link key={`${r.kind}-${r.id}`} to={r.href}>
                <span>{r.title}</span>
                <Badge>{r.kind}</Badge>
              </Link>
            ))}
            {query.length < 2 ? (
              <p className="muted">Type at least two characters to search.</p>
            ) : (
              !results.length && <p className="muted">No matching results.</p>
            )}
          </div>
        </Modal>
      )}
    </div>
  );
}
