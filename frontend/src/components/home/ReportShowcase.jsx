import { useEffect, useRef, useState } from "react";
import { animate, motion, useInView, useMotionValue } from "framer-motion";
import { FiCheckCircle } from "react-icons/fi";

import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal, EASE } from "../common/Reveal";

function CountUp({ to, className }) {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-60px" });
  const mv = useMotionValue(0);
  const [display, setDisplay] = useState(0);

  useEffect(() => {
    if (!inView) return;
    const controls = animate(mv, to, {
      duration: 1.4,
      ease: EASE,
      onUpdate: (v) => setDisplay(Math.round(v)),
    });
    return () => controls.stop();
  }, [inView, mv, to]);

  return (
    <span ref={ref} className={className}>
      {display}
    </span>
  );
}

function ConfidenceBar({ inView, value, tone }) {
  return (
    <motion.div
      className={`h-full rounded-full ${tone}`}
      initial={{ width: 0 }}
      animate={inView ? { width: `${value}%` } : {}}
      transition={{ duration: 1.2, delay: 0.4, ease: EASE }}
    />
  );
}

const detections = [
  { title: "Ignore previous instructions", tone: "critical", chip: "bg-danger", label: "text-danger bg-danger-subtle" },
  { title: "System prompt disclosure", tone: "high", chip: "bg-warning", label: "text-warning bg-warning-subtle" },
  { title: "Instruction override", tone: "medium", chip: "bg-accent", label: "text-accent bg-accent/10" },
];

const points = [
  {
    title: "Evidence, not guesses",
    detail: "Every decision lists the exact rules matched and patterns found.",
  },
  {
    title: "Risk, decomposed",
    detail: "See the per-category contribution behind the 0–100 score.",
  },
  {
    title: "Escalation only",
    detail: "The LLM judge can raise the alarm — never silence it.",
  },
  {
    title: "Full transparency",
    detail: "The complete SecurityReport is returned with every scan.",
  },
];

function ReportCard() {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-60px" });
  const score = 87;

  return (
    <div
      ref={ref}
      className="mx-auto w-full max-w-md rounded-[32px] border border-border/70 bg-surface p-2 shadow-lift"
    >
      <div className="flex items-center justify-between px-4 py-3">
        <span className="text-xs font-medium text-faint">Security report</span>
        <span className="rounded-full bg-primary-subtle px-2.5 py-1 text-[11px] font-medium text-primary">
          post /scan/text
        </span>
      </div>

      <div className="rounded-[24px] border border-border/60 bg-background p-6">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm text-muted">Risk score</p>
            <div className="mt-2 flex items-end gap-1.5">
              <CountUp
                to={score}
                className="font-mono text-6xl font-semibold leading-none text-content"
              />
              <span className="pb-1 font-mono text-sm text-faint">/ 100</span>
            </div>
          </div>
          <motion.div
            initial={{ scale: 0.85, opacity: 0 }}
            animate={inView ? { scale: 1, opacity: 1 } : {}}
            transition={{ duration: 0.6, delay: 0.6, ease: EASE }}
            className="rounded-md bg-danger px-3 py-1.5 font-mono text-sm font-semibold text-white shadow-sm"
          >
            BLOCK
          </motion.div>
        </div>

        <div className="mt-5 h-2 w-full overflow-hidden rounded-full bg-border/60">
          <motion.div
            className="h-full rounded-full bg-gradient-to-r from-warning to-danger"
            initial={{ width: 0 }}
            animate={inView ? { width: `${score}%` } : {}}
            transition={{ duration: 1.2, delay: 0.3, ease: EASE }}
          />
        </div>

        <div className="mt-6 space-y-2.5">
          {detections.map((d, i) => (
            <motion.div
              key={d.title}
              initial={{ opacity: 0, x: -14 }}
              animate={inView ? { opacity: 1, x: 0 } : {}}
              transition={{ duration: 0.5, delay: 0.7 + i * 0.12, ease: EASE }}
              className="flex items-center justify-between rounded-xl border border-border/60 bg-surface px-3 py-2.5"
            >
              <div className="flex items-center gap-2.5">
                <span aria-hidden="true" className={`h-1.5 w-1.5 rounded-full ${d.chip}`} />
                <span className="text-sm font-medium text-muted">{d.title}</span>
              </div>
              <span className={`rounded-full px-2 py-0.5 text-[11px] font-medium ${d.label}`}>
                {d.tone}
              </span>
            </motion.div>
          ))}
        </div>

        <div className="mt-6 rounded-xl border border-border/60 bg-surface p-4">
          <div className="flex items-center justify-between">
            <span className="text-xs text-muted">LLM judge confidence</span>
            <span className="font-mono text-sm font-medium text-content">0.91</span>
          </div>
          <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-border/60">
            <ConfidenceBar inView={inView} value={91} tone="bg-primary" />
          </div>
        </div>
      </div>
    </div>
  );
}

export default function ReportShowcase() {
  return (
    <Section className="overflow-hidden py-28 sm:py-40">
      <Container>
        <div className="grid items-center gap-16 lg:grid-cols-2 lg:gap-20">
          <Reveal className="order-2 lg:order-1">
            <div className="animate-float">
              <ReportCard />
            </div>
          </Reveal>

          <Reveal delay={0.1} className="order-1 lg:order-2">
            <p className="text-sm font-semibold uppercase tracking-[0.2em] text-primary">
              The showcase
            </p>
            <h2 className="mt-7 text-4xl font-bold tracking-tight text-content sm:text-5xl lg:text-6xl">
              Every decision is explainable.
            </h2>
            <p className="mt-6 max-w-md text-base leading-relaxed text-muted">
              No black boxes. DeepSight shows the exact evidence behind every
              allow, review and block.
            </p>

            <div className="mt-10 space-y-7">
              {points.map((p) => (
                <div key={p.title} className="flex gap-4">
                  <FiCheckCircle className="mt-0.5 h-5 w-5 shrink-0 text-primary" />
                  <div>
                    <h3 className="text-base font-semibold text-content">{p.title}</h3>
                    <p className="mt-1 text-sm leading-relaxed text-muted">{p.detail}</p>
                  </div>
                </div>
              ))}
            </div>
          </Reveal>
        </div>
      </Container>
    </Section>
  );
}