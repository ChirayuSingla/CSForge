import { useEffect, useRef } from "react";
import * as monaco from "monaco-editor";
import type { editor } from "monaco-editor";
import EditorWorker from "monaco-editor/esm/vs/editor/editor.worker.js?worker";
import JsonWorker from "monaco-editor/esm/vs/language/json/json.worker.js?worker";
import CssWorker from "monaco-editor/esm/vs/language/css/css.worker.js?worker";
import HtmlWorker from "monaco-editor/esm/vs/language/html/html.worker.js?worker";
import TypeScriptWorker from "monaco-editor/esm/vs/language/typescript/ts.worker.js?worker";

(self as any).MonacoEnvironment = {
  getWorker: (_workerId: string, label: string) => {
    if (label === "json") return new JsonWorker();
    if (["css", "scss", "less"].includes(label)) return new CssWorker();
    if (["html", "handlebars", "razor"].includes(label))
      return new HtmlWorker();
    if (["typescript", "javascript"].includes(label))
      return new TypeScriptWorker();
    return new EditorWorker();
  },
};
export function DiffEditor({
  height,
  language,
  theme,
  original,
  modified,
  options,
}: {
  height: string;
  language: string;
  theme: string;
  original: string;
  modified: string;
  options: editor.IStandaloneDiffEditorConstructionOptions;
}) {
  const container = useRef<HTMLDivElement>(null);
  const latestOptions = useRef(options);
  latestOptions.current = options;
  useEffect(() => {
    if (!container.current) return;
    const instance = monaco.editor.createDiffEditor(container.current, {
      ...latestOptions.current,
      theme,
      originalAriaLabel: "Original code",
      modifiedAriaLabel: "Proposed code",
    });
    const originalModel = monaco.editor.createModel(original, language);
    const proposedModel = monaco.editor.createModel(modified, language);
    instance.setModel({ original: originalModel, modified: proposedModel });
    return () => {
      // Detach the models before disposing them. Disposing attached models
      // causes Monaco to report a diff-widget lifecycle error on navigation.
      instance.setModel(null);
      instance.dispose();
      originalModel.dispose();
      proposedModel.dispose();
    };
  }, [original, modified, language, theme]);
  return <div ref={container} style={{ height, width: "100%" }} />;
}
export default function CodeEditor({
  path,
  language,
  value,
  onChange,
  findings = [],
  onFinding,
}: {
  path: string;
  language: string;
  value: string;
  onChange: (s: string) => void;
  findings?: any[];
  onFinding?: (f: any) => void;
}) {
  const container = useRef<HTMLDivElement>(null);
  const ref = useRef<editor.IStandaloneCodeEditor | null>(null);
  const decorations = useRef<editor.IEditorDecorationsCollection | null>(null);
  const current = useRef({ findings, onFinding, onChange, value });
  current.current = { findings, onFinding, onChange, value };
  const syncing = useRef(false);
  const decorate = () => {
    const ed = ref.current;
    if (!ed) return;
    decorations.current?.clear();
    decorations.current = ed.createDecorationsCollection(
      current.current.findings.map((f) => ({
        range: new monaco.Range(f.line, 1, f.end_line, 1),
        options: {
          isWholeLine: true,
          className: `finding-line finding-${f.category}`,
          glyphMarginClassName: `finding-glyph finding-${f.category}`,
          hoverMessage: { value: `${f.title}\n\n${f.explanation}` },
        },
      })),
    );
  };
  useEffect(() => {
    if (!container.current) return;
    const model = monaco.editor.createModel(current.current.value, language);
    const instance = monaco.editor.create(container.current, {
      model,
      ariaLabel: "Editor content",
      theme:
        document.documentElement.dataset.theme === "light" ? "vs" : "vs-dark",
      fontSize: 13,
      fontFamily: "Cascadia Code, Consolas, monospace",
      minimap: { enabled: false },
      padding: { top: 18 },
      scrollBeyondLastLine: false,
      automaticLayout: true,
      glyphMargin: true,
      tabSize: 4,
      wordWrap: "on",
      smoothScrolling: true,
      bracketPairColorization: { enabled: true },
    });
    ref.current = instance;
    decorate();
    const change = instance.onDidChangeModelContent(() => {
      if (!syncing.current) current.current.onChange(model.getValue());
    });
    const mouse = instance.onMouseDown((e) => {
      const line = e.target.position?.lineNumber;
      const finding = current.current.findings.find(
        (f) => line && line >= f.line && line <= f.end_line,
      );
      if (finding) current.current.onFinding?.(finding);
    });
    const themeObserver = new MutationObserver(() =>
      monaco.editor.setTheme(
        document.documentElement.dataset.theme === "light" ? "vs" : "vs-dark",
      ),
    );
    themeObserver.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ["data-theme"],
    });
    return () => {
      change.dispose();
      mouse.dispose();
      themeObserver.disconnect();
      decorations.current?.clear();
      decorations.current = null;
      // This component owns the model. Detach it before disposing the widget
      // so queued render callbacks cannot read a model that has been destroyed.
      instance.setModel(null);
      instance.dispose();
      model.dispose();
      ref.current = null;
    };
  }, [path, language]);
  useEffect(() => {
    const model = ref.current?.getModel();
    if (model && model.getValue() !== value) {
      syncing.current = true;
      try {
        model.setValue(value);
      } finally {
        syncing.current = false;
      }
    }
  }, [value, path, language]);
  useEffect(() => {
    decorate();
  }, [findings, path]);
  return (
    <div
      ref={container}
      style={{ height: "100%", width: "100%", minWidth: 0 }}
    />
  );
}
