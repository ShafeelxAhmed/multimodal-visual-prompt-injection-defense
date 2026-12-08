import { motion } from "framer-motion";

import Card from "../common/Card";
import Loading from "../common/Loading";
import ErrorMessage from "../common/ErrorMessage";
import { EASE } from "../common/Reveal";
import CountUp from "./CountUp";

const RADIUS = 45;
const CIRCUMFERENCE = 2 * Math.PI * RADIUS;

export default function RiskOverview({ totals = null, loading = true, error = null }) {
  if (error) {
    return (
      <Card className="p-6">
        <ErrorMessage message="Unable to load risk overview." />
      </Card>
    );
  }

  if (loading || !totals) {
    return (
      <Card className="p-6">
        <Loading label="Loading risk overview…" />
      </Card>
    );
  }

  const segments = [
    { label: "Safe", value: totals.safe, stroke: "stroke-success", dot: "bg-success" },
    { label: "Review", value: totals.review, stroke: "stroke-warning", dot: "bg-warning" },
    { label: "Blocked", value: totals.blocked, stroke: "stroke-danger", dot: "bg-danger" },
  ];

  let cumulative = 0;
  const arcs = segments.map((s) => {
    const pct = totals.totalScans > 0 ? (s.value / totals.totalScans) * 100 : 0;
    const len = (pct / 100) * CIRCUMFERENCE;
    const arc = { ...s, pct, len, offset: -cumulative };
    cumulative += len;
    return arc;
  });

  return (
    <Card className="flex h-full flex-col p-6 sm:p-7">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-semibold text-content">
          Risk distribution
        </h2>
        <span className="font-mono text-[11px] text-faint">all scans</span>
      </div>

      <div className="mt-6 flex flex-1 flex-col items-center justify-center gap-7">
        <motion.div
          initial={{ opacity: 0, scale: 0.92 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true, margin: "-40px" }}
          transition={{ duration: 0.7, ease: EASE }}
          className="relative h-40 w-40"
        >
          <svg viewBox="0 0 120 120" className="h-full w-full -rotate-90">
            <circle
              cx={60}
              cy={60}
              r={RADIUS}
              fill="none"
              strokeWidth={15}
              className="stroke-border/50"
            />
            {arcs.map((a) => (
              <circle
                key={a.label}
                cx={60}
                cy={60}
                r={RADIUS}
                fill="none"
                strokeWidth={15}
                className={a.stroke}
                strokeLinecap="round"
                strokeDasharray={`${Math.max(0, a.len - 1.5)} ${CIRCUMFERENCE}`}
                strokeDashoffset={a.offset}
              />
            ))}
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <CountUp
              to={totals.totalScans}
              className="font-mono text-2xl font-semibold leading-none text-content"
            />
            <span className="mt-1 text-xs text-muted">scans analyzed</span>
          </div>
        </motion.div>

        <ul className="grid w-full max-w-xs grid-cols-3 gap-2">
          {arcs.map((a) => (
            <li
              key={a.label}
              className="flex flex-col items-center rounded-xl border border-border/60 bg-background px-2 py-3 text-center"
            >
              <span className="flex items-center gap-1.5 text-xs text-muted">
                <span className={`h-1.5 w-1.5 shrink-0 rounded-full ${a.dot}`} />
                {a.label}
              </span>
              <span className="mt-1.5 font-mono text-xl font-semibold leading-none text-content">
                {a.value}
              </span>
              <span className="mt-1 font-mono text-[11px] text-faint">
                {Math.round(a.pct)}%
              </span>
            </li>
          ))}
        </ul>
      </div>
    </Card>
  );
}