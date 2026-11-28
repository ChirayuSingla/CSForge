import React from "react";
import ReactDOM from "react-dom/client";
import type { Root } from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Workspace from "./layouts/Workspace";
import Dashboard from "./pages/Dashboard";
import Settings from "./pages/Settings";
import { Lesson } from "./pages/Academy";
import Learning, { TopicPage, UnitPage } from "./pages/Learning";
import Practice, { ProblemDetail } from "./pages/Practice";
import Notes from "./pages/Notes";
import Companies from "./pages/Companies";
import Interviews from "./pages/Interviews";
import { lazy, Suspense } from "react";
import { Loading } from "./components/ui";
import ErrorBoundary from "./components/ErrorBoundary";
const CodeLab = lazy(() => import("./pages/CodeLab"));
const DatabasePlayground = lazy(() => import("./pages/DatabasePlayground"));
import "./styles/app.css";
import "./styles/modules.css";
import "./styles/learning.css";

const cachedRoot: Root | undefined = import.meta.hot?.data.root;
const root =
  cachedRoot ?? ReactDOM.createRoot(document.getElementById("root")!);
if (import.meta.hot) import.meta.hot.data.root = root;
root.render(
  <React.StrictMode>
    <ErrorBoundary>
      <BrowserRouter>
        <Suspense fallback={<Loading />}>
          <Routes>
            <Route element={<Workspace />}>
              <Route index element={<Dashboard />} />
              <Route path="settings" element={<Settings />} />
              <Route path="lab" element={<CodeLab />} />
              <Route path="academy" element={<Learning />} />
              <Route path="academy/:id" element={<TopicPage />} />
              <Route path="academy/legacy/:id" element={<Lesson />} />
              <Route path="learn/:id" element={<UnitPage />} />
              <Route path="databases" element={<DatabasePlayground />} />
              <Route path="practice" element={<Practice />} />
              <Route path="practice/:id" element={<ProblemDetail />} />
              <Route path="notes" element={<Notes />} />
              <Route path="companies" element={<Companies />} />
              <Route path="interviews" element={<Interviews />} />
              <Route
                path="*"
                element={
                  <div className="empty">
                    <h1>Page not found</h1>
                    <a href="/">Return to your dashboard</a>
                  </div>
                }
              />
            </Route>
          </Routes>
        </Suspense>
      </BrowserRouter>
    </ErrorBoundary>
  </React.StrictMode>,
);
