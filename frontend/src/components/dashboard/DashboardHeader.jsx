import { motion } from "framer-motion";
import { FiArrowUpRight, FiPlus, FiShield } from "react-icons/fi";

import Button from "../common/Button";
import { EASE } from "../common/Reveal";

const AGENTS = [
  { value: "all", label: "All agents" },
  { value: "1", label: "Agent 1" },
  { value: "2", label: "Agent 2" },
];

export default function DashboardHeader({ agent = "all", setAgent = () => {} }) {
  return (
    <section className="relative col-span-12 overflow-hidden rounded-3xl border border-border/70 bg-gradient-to-br from-primary-subtle via-surface to-surface p-6 shadow-card sm:p-9">
      <FiShield className="pointer-events-none absolute -bottom-10 -right-10 h-64 w-64 text-primary opacity-[0.08]" />

      <div className="relative flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, ease: EASE }}
        >
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-primary">
            Security analytics
          </p>
          <h1 className="mt-3 text-4xl font-bold tracking-tight text-content sm:text-5xl">
            Scan dashboard
          </h1>
          <p className="mt-3 max-w-xl text-base leading-relaxed text-muted">
            Every input your models receive — measured, reviewed and blocked in
            one place.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.1, ease: EASE }}
          className="flex flex-wrap items-center gap-3"
        >
          <span className="inline-flex items-center gap-2 rounded-full border border-border/70 bg-background px-3 py-1.5 font-mono text-xs text-muted">
            <span className="relative flex h-2 w-2">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-success opacity-60" />
              <span className="relative inline-flex h-2 w-2 rounded-full bg-success" />
            </span>
            live · last 7 days
          </span>
          <label className="flex items-center gap-2 rounded-full border border-border/70 bg-background px-3 py-1.5 font-mono text-xs text-muted">
            <span>agent</span>
            <select
              value={agent}
              onChange={(e) => setAgent(e.target.value)}
              className="cursor-pointer bg-transparent font-mono text-xs font-medium text-content focus:outline-none"
              aria-label="Filter dashboard by agent"
            >
              {AGENTS.map((a) => (
                <option key={a.value} value={a.value}>
                  {a.label}
                </option>
              ))}
            </select>
          </label>
          <Button to="/playground" size="md">
            <FiPlus className="h-4 w-4" />
            New scan
            <FiArrowUpRight className="h-4 w-4" />
          </Button>
        </motion.div>
      </div>
    </section>
  );
}