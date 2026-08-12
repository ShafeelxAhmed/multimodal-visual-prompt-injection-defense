import { useRef } from "react";
import { motion, useInView } from "framer-motion";

import Card from "../common/Card";
import Loading from "../common/Loading";
import ErrorMessage from "../common/ErrorMessage";
import { EASE } from "../common/Reveal";

const W = 640;
const H = 240;
const PAD_X = 14;
const PAD_Y = 22;
const MAX_RISK = 100;

function buildChart(data) {
  const n = data.length;
  const pts = data.map((d, i) => {
    const x = PAD_X + (i * (W - PAD_X * 2)) / (n - 1);
    const y = H - PAD_Y - (d.risk / MAX_RISK) * (H - PAD_Y * 2);
    return { ...d, x, y };
  });
  const line = pts
    .map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`)
    .join(" ");
  const area = `${line} L${pts[n - 1].x},${H - PAD_Y} L${pts[0].x},${H - PAD_Y} Z`;
  const grid = [0, 25, 50, 75, 100].map((v) => {
    const y = H - PAD_Y - (v / MAX_RISK) * (H - PAD_Y * 2);
    return { value: v, y };
  });
  return { pts, line, area, grid };
}

function RiskChart({ data }) {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-60px" });
  const { pts, line, area, grid } = buildChart(data);

  const avg = Math.round(
    data.reduce((sum, d) => sum + d.risk, 0) / data.length,
  );
  const blockedToday = data[data.length - 1].blocked;
  return (
    <div>
      <div className="flex flex-wrap items-center gap-3">
        <span className="rounded-full border border-border/70 bg-background px-3 py-1 font-mono text-xs text-muted">
          avg risk <span className="font-semibold text-content">{avg}</span>
        </span>
        <span className="rounded-full border border-border/70 bg-background px-3 py-1 font-mono text-xs text-muted">
          blocked today{" "}
          <span className="font-semibold text-danger">{blockedToday}</span>
        </span>
      </div>

      <div ref={ref} className="mt-5">
        <svg
          viewBox={`0 0 ${W} ${H}`}
          className="h-auto w-full"
          role="img"
          aria-label="Average risk score over the last seven days"
        >
          <defs>
            <linearGradient id="riskFill" x1="0" y1="0" x2="0" y2="1">
              <stop
                offset="0%"
                stopColor="var(--color-primary)"
                stopOpacity="0.22"
              />
              <stop offset="100%" stopColor="var(--color-primary)" stopOpacity="0" />
            </linearGradient>
          </defs>

          {grid.map((g) => (
            <g key={g.value}>
              <line
                x1={PAD_X}
                x2={W - PAD_X}
                y1={g.y}
                y2={g.y}
                strokeWidth={1}
                className="stroke-border/60"
              />
              <text
                x={W - PAD_X - 4}
                y={g.y - 4}
                textAnchor="end"
                fontSize={10}
                className="fill-faint font-mono"
              >
                {g.value}
              </text>
            </g>
          ))}

          <motion.path
            d={area}
            fill="url(#riskFill)"
            initial={{ opacity: 0 }}
            animate={inView ? { opacity: 1 } : {}}
            transition={{ duration: 0.8, delay: 0.5, ease: EASE }}
          />

          <motion.path
            d={line}
            fill="none"
            stroke="var(--color-primary)"
            strokeWidth={2.5}
            strokeLinecap="round"
            strokeLinejoin="round"
            initial={{ pathLength: 0 }}
            animate={inView ? { pathLength: 1 } : {}}
            transition={{ duration: 1.4, ease: EASE }}
          />

          {pts.map((p, i) => (
            <motion.circle
              key={p.day}
              cx={p.x}
              cy={p.y}
              r={3.5}
              fill="var(--color-surface)"
              stroke="var(--color-primary)"
              strokeWidth={2}
              initial={{ opacity: 0, scale: 0.6 }}
              animate={inView ? { opacity: 1, scale: 1 } : {}}
              transition={{ duration: 0.3, delay: 0.2 + i * 0.08, ease: EASE }}
            />
          ))}

          {pts.map((p) => (
            <text
              key={`${p.day}-x`}
              x={p.x}
              y={H - 6}
              textAnchor="middle"
              fontSize={10}
              className="fill-faint font-mono"
            >
              {p.day}
            </text>
          ))}
        </svg>
      </div>
    </div>
  );
}

export default function RiskOverTime({ data = [], loading = true, error = null }) {
  if (error) {
    return (
      <Card className="h-full p-6 sm:p-7">
        <ErrorMessage message="Unable to load risk trend." />
      </Card>
    );
  }

  if (loading) {
    return (
      <Card className="h-full p-6 sm:p-7">
        <Loading label="Loading risk trend…" />
      </Card>
    );
  }

  if (data.length < 2) {
    return (
      <Card className="h-full p-6 sm:p-7">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-content">Risk over time</h2>
          <span className="font-mono text-[11px] text-faint">avg score · 7 days</span>
        </div>
        <p className="mt-6 font-mono text-xs text-faint">
          Not enough activity to chart yet.
        </p>
      </Card>
    );
  }

  return (
    <Card className="h-full p-6 sm:p-7">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-semibold text-content">Risk over time</h2>
        <span className="font-mono text-[11px] text-faint">avg score · 7 days</span>
      </div>
      <div className="mt-6">
        <RiskChart data={data} />
      </div>
    </Card>
  );
}