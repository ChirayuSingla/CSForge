import { useState } from "react";
import { Badge, Button } from "../../components/ui";

export default function ComplexityLab({ simulation }: { simulation: any }) {
  const [n, setN] = useState(8);
  const [step, setStep] = useState(0);
  const [pattern, setPattern] = useState(simulation.variant || "linear");
  const kind = simulation.kind;
  const branches = simulation.branches || 2;
  if (["array", "trace"].includes(kind))
    return (
      <div className="complexity-lab">
        <h2>Trace the invariant</h2>
        <div className="trace-cells">
          {simulation.cells.map((v: any, i: number) => (
            <div
              key={i}
              className={
                i === Math.min(step, simulation.cells.length - 1)
                  ? "current"
                  : ""
              }
            >
              <span>{String(v)}</span>
              <small>{i}</small>
            </div>
          ))}
        </div>
        <p>{simulation.steps[step]}</p>
        <div className="button-row">
          <Button
            variant="ghost"
            disabled={!step}
            onClick={() => setStep(step - 1)}
          >
            Previous
          </Button>
          <Button
            variant="secondary"
            disabled={step === simulation.steps.length - 1}
            onClick={() => setStep(step + 1)}
          >
            Next state
          </Button>
          <Button variant="ghost" onClick={() => setStep(0)}>
            Reset
          </Button>
        </div>
      </div>
    );
  const logarithm = Math.floor(Math.log2(Math.max(1, n)));
  let capacity = 1,
    copies = 0;
  for (let size = 0; size < n; size++) {
    if (size === capacity) {
      copies += size;
      capacity *= 2;
    }
  }
  const values =
    kind === "recursion-tree"
      ? Array.from({ length: logarithm + 1 }, (_, level) => ({
          label: `Level ${level}`,
          count: branches ** level,
          size: Math.max(1, Math.floor(n / 2 ** level)),
          work: branches ** level * Math.max(1, Math.floor(n / 2 ** level)),
        }))
      : [];
  const loops =
    pattern === "halving"
      ? logarithm
      : pattern === "triangular"
        ? (n * (n + 1)) / 2
        : pattern === "quadratic"
          ? n * n
          : n;
  const curves = [
    { name: "1", color: "#a8b3c7", fn: (_: number) => 1 },
    { name: "log₂ n", color: "#65c7eb", fn: (x: number) => Math.log2(x) },
    { name: "n", color: "#8fd8a9", fn: (x: number) => x },
    { name: "n log₂ n", color: "#a792ec", fn: (x: number) => x * Math.log2(x) },
    { name: "n²", color: "#e6bd72", fn: (x: number) => x * x },
    { name: "2ⁿ", color: "#ee8b8b", fn: (x: number) => 2 ** x },
    {
      name: "n!",
      color: "#ed92ce",
      fn: (x: number) => {
        let p = 1;
        for (let i = 2; i <= x; i++) p *= i;
        return p;
      },
    },
  ];
  return (
    <div className="complexity-lab">
      <div className="section-heading">
        <h2>
          {kind === "dynamic-array"
            ? "Amortized append model"
            : kind === "recursion-tree"
              ? `Recursion tree: ${branches}T(n/2)+n`
              : kind === "loop-count"
                ? "Count actual transitions"
                : "Compare growth functions"}
        </h2>
        <Badge>Operation model</Badge>
      </div>
      <label className="range-label">
        Input size n = <strong>{n}</strong>
        <input
          aria-label="Simulation input size"
          type="range"
          min="1"
          max={kind === "recursion-tree" ? "6" : "64"}
          value={kind === "recursion-tree" ? Math.round(Math.log2(n)) : n}
          onChange={(e) =>
            setN(
              kind === "recursion-tree"
                ? 2 ** Number(e.target.value)
                : Number(e.target.value),
            )
          }
        />
      </label>
      {kind === "dynamic-array" ? (
        <>
          <div className="learning-stats">
            <div>
              <strong>{n}</strong>
              <span>new writes</span>
            </div>
            <div>
              <strong>{copies}</strong>
              <span>existing values copied</span>
            </div>
            <div>
              <strong>{capacity}</strong>
              <span>final capacity</span>
            </div>
          </div>
          <div className="capacity-cells">
            {Array.from({ length: capacity }, (_, i) => (
              <span key={i} className={i < n ? "filled" : ""} />
            ))}
          </div>
          <p>
            {n + copies} total element writes / {n} appends ={" "}
            {((n + copies) / n).toFixed(2)} writes per append for this prefix. A
            resize still has a linear individual cost.
          </p>
          <p className="muted small">
            The geometric series bounds all copies below 2n. This calculation
            needs no random input distribution.
          </p>
        </>
      ) : kind === "recursion-tree" ? (
        <>
          <table>
            <thead>
              <tr>
                <th>Level</th>
                <th>Nodes</th>
                <th>Size each</th>
                <th>Combined work</th>
              </tr>
            </thead>
            <tbody>
              {values.map((v) => (
                <tr key={v.label}>
                  <td>{v.label}</td>
                  <td>{v.count}</td>
                  <td>{v.size}</td>
                  <td>{v.work}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p>
            {logarithm} internal levels contribute{" "}
            {values.slice(0, -1).reduce((sum, v) => sum + v.work, 0)} work, plus{" "}
            {branches ** logarithm} unit leaves ={" "}
            {values.reduce((sum, v) => sum + v.work, 0)}. This is the modeled
            algorithm’s cost; evaluating the formula itself is a different
            program.
          </p>
        </>
      ) : kind === "loop-count" ? (
        <>
          <select
            aria-label="Loop pattern"
            value={pattern}
            onChange={(e) => setPattern(e.target.value)}
          >
            <option value="linear">One scan: n</option>
            <option value="quadratic">Two full nested scans: n²</option>
            <option value="triangular">Changing inner bound: 1+…+n</option>
            <option value="halving">Integer halving until ≤1</option>
          </select>
          <div className="operation-count">
            {loops.toLocaleString()}
            <span>body executions</span>
          </div>
          <p>
            {pattern === "halving"
              ? `After k steps the value is floor(n/2ᵏ); floor(log₂ ${n})=${logarithm}.`
              : pattern === "triangular"
                ? `The inner loop runs 1,2,…,${n} times, giving n(n+1)/2=${loops}.`
                : pattern === "quadratic"
                  ? `${n} outer iterations each perform ${n} inner iterations.`
                  : `Each of ${n} values contributes exactly one counted transition.`}
          </p>
          <p className="muted small">
            This counter excludes parsing and output and assumes bounded-cost
            loop bodies. Change those assumptions and re-derive the program
            cost.
          </p>
        </>
      ) : (
        <>
          <svg
            viewBox="0 0 600 220"
            role="img"
            aria-label="Growth functions on a logarithmic vertical scale"
          >
            <line
              x1="35"
              y1="195"
              x2="585"
              y2="195"
              stroke="currentColor"
              opacity=".3"
            />
            <text x="5" y="15" fill="currentColor" fontSize="10">
              log₁₀(work + 1)
            </text>
            {curves.map((c) => (
              <polyline
                key={c.name}
                points={Array.from(
                  { length: 64 },
                  (_, i) =>
                    `${35 + (i / 63) * 550},${195 - (Math.min(90, Math.log10(c.fn(i + 1) + 1)) / 90) * 170}`,
                ).join(" ")}
                fill="none"
                stroke={c.color}
                strokeWidth="2"
              />
            ))}
            <line
              x1={35 + ((n - 1) / 63) * 550}
              x2={35 + ((n - 1) / 63) * 550}
              y1="25"
              y2="195"
              stroke="currentColor"
              strokeDasharray="4 4"
              opacity=".5"
            />
            <text x="560" y="214" fill="currentColor" fontSize="11">
              n = 64
            </text>
          </svg>
          <div className="growth-values">
            {curves.map((c) => (
              <div key={c.name}>
                <span style={{ color: c.color }}>{c.name}</span>
                <strong>
                  {c.fn(n) < 1e7
                    ? c
                        .fn(n)
                        .toLocaleString(undefined, { maximumFractionDigits: 1 })
                    : c.fn(n).toExponential(2)}
                </strong>
              </div>
            ))}
          </div>
          <p className="muted small">
            The vertical scale is logarithmic so exponential and factorial
            growth remain visible. These are mathematical operation counts with
            unit coefficients, not measured runtimes. Big O describes a bound; Θ
            a tight bound; Ω a lower bound; little o and ω strict growth
            separation.
          </p>
        </>
      )}
    </div>
  );
}
