import { useEffect, useRef, useState } from "react";
import { animate, motion, useInView, useMotionValue } from "framer-motion";
import {
  AlertTriangle,
  CheckCircle,
  Cpu,
  Eye,
  FileText,
  Flag,
  Shield,
  ShieldOff,
  Terminal,
} from "lucide-react";

import Card from "../common/Card";
import Badge from "../common/Badge";
import { EASE } from "../common/Reveal";
import {
  decisionMeta,
  severityChipFor,
  severityTone,
} from "../../lib/security";

const donutColor = {
  safe: "#2e7d32",
  low: "#2e7d32",
  medium: "#b26a00",
  high: "#d83b30",
  critical: "#d83b30",
};

const RADIUS = 46;
const CIRCUMFERENCE = 2 * Math.PI * RADIUS;

function CountUp({ to, className }) {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-40px" });
  const mv = useMotionValue(0);
  const [display, setDisplay] = useState(0);

  useEffect(() => {
    if (!inView) return;
    const controls = animate(mv, to, {
      duration: 1.1,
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

function RiskDonut({ report }) {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-40px" });
  const score = report.risk?.risk_score ?? 0;
  const level = report.risk?.risk_level ?? "safe";
  const color = donutColor[level] ?? "#2e7d32";

  return (
    <div
      ref={ref}
      className="relative flex h-44 w-44 items-center justify-center"
    >
      <svg viewBox="0 0 120 120" className="h-full w-full -rotate-90">
        <circle
          cx={60}
          cy={60}
          r={RADIUS}
          fill="none"
          strokeWidth={13}
          className="stroke-border/60"
        />
        <motion.circle
          cx={60}
          cy={60}
          r={RADIUS}
          fill="none"
          strokeWidth={13}
          stroke={color}
          strokeLinecap="round"
          strokeDasharray={CIRCUMFERENCE}
          initial={{ strokeDashoffset: CIRCUMFERENCE }}
          animate={
            inView ? { strokeDashoffset: CIRCUMFERENCE * (1 - score / 100) } : {}
          }
          transition={{ duration: 1.3, ease: EASE }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <CountUp
          to={score}
          className="font-mono text-4xl font-semibold leading-none text-content"
        />
        <span className="mt-1 font-mono text-[10px] text-faint">risk / 100</span>
      </div>
    </div>
  );
}

function Stage({ icon: Icon, name, detail, tone = "neutral", connected }) {
  const toneChip = {
    success: "bg-success-subtle text-success",
    warning: "bg-warning-subtle text-warning",
    danger: "bg-danger-subtle text-danger",
    neutral: "bg-background text-muted",
  }[tone];

  return (
    <li className="relative flex flex-1 flex-col items-center gap-2 text-center">
      {connected && (
        <span className="absolute left-1/2 top-5 hidden h-0.5 w-full -translate-x-0 bg-border lg:block" />
      )}
      <span
        className={`relative z-10 flex h-10 w-10 items-center justify-center rounded-xl ${toneChip}`}
      >
        <Icon className="h-4 w-4" />
      </span>
      <div>
        <p className="font-mono text-xs font-medium text-content">{name}</p>
        <p className="mt-0.5 font-mono text-[11px] text-faint">{detail}</p>
      </div>
    </li>
  );
}

function PipelineTrace({ report }) {
  const meta = report.metadata ?? {};
  const extraction = meta.extraction ?? {};
  const preprocessing = meta.preprocessing ?? {};
  const llm = meta.llm_analysis ?? null;
  const blocked = report.decision?.action === "block";

  const stages = [
    {
      icon: FileText,
      name: "Extract",
      tone: extraction.status === "error" ? "danger" : "success",
      detail: meta.input_type ?? "text",
    },
    {
      icon: Terminal,
      name: "De-obfuscate",
      tone: preprocessing.status === "completed" ? "warning" : "success",
      detail:
        (preprocessing.applied_steps ?? []).length > 0
          ? `${preprocessing.applied_steps.length} steps`
          : "unchanged",
    },
    {
      icon: AlertTriangle,
      name: "Rules",
      tone: report.matches?.length ? "warning" : "success",
      detail: `${report.matches?.length ?? 0} matched`,
    },
    {
      icon: Shield,
      name: "Risk",
      tone: ["medium", "high", "critical"].includes(report.risk?.risk_level)
        ? "warning"
        : "success",
      detail: report.risk?.risk_level ?? "safe",
    },
    {
      icon: Cpu,
      name: "LLM judge",
      tone: !llm
        ? "neutral"
        : llm.status !== "completed"
          ? "danger"
          : llm.is_malicious
            ? "warning"
            : "success",
      detail: !llm
        ? blocked
          ? "rule block"
          : "no key"
        : llm.model ?? llm.provider ?? "",
    },
    {
      icon: Flag,
      name: "Decision",
      tone: decisionMeta[report.decision?.action]?.tone ?? "neutral",
      detail: report.decision?.action ?? "allow",
    },
  ];

  return (
    <div>
      <p className="text-xs font-semibold uppercase tracking-wide text-faint">
        Pipeline trace
      </p>
      <ul className="mt-4 grid grid-cols-2 gap-5 sm:grid-cols-3 lg:flex">
        {stages.map((s, i) => (
          <Stage key={s.name} {...s} connected={i < stages.length - 1} />
        ))}
      </ul>
    </div>
  );
}

function DecisionBanner({ report }) {
  const decision = report.decision ?? {};
  const action = decision.action ?? "allow";
  const meta = decisionMeta[action] ?? decisionMeta.allow;

  return (
    <div
      className={`flex flex-col gap-4 rounded-2xl border p-5 sm:flex-row sm:items-center sm:justify-between ${
        action === "block"
          ? "border-danger/20 bg-danger-subtle"
          : action === "review"
            ? "border-warning/20 bg-warning-subtle"
            : "border-success/20 bg-success-subtle"
      }`}
    >
      <div className="flex items-center gap-4">
        <span
          className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl ${meta.chip}`}
        >
          {action === "allow" ? (
            <CheckCircle className="h-6 w-6" />
          ) : action === "review" ? (
            <Eye className="h-6 w-6" />
          ) : (
            <AlertTriangle className="h-6 w-6" />
          )}
        </span>
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <p className="text-lg font-semibold text-content">{meta.label}</p>
            {decision.judge_escalated && (
              <Badge tone="primary" size="sm">
                escalated by LLM judge
              </Badge>
            )}
          </div>
          <p className="mt-0.5 text-sm text-muted">
            {decision.reason || meta.copy}
          </p>
        </div>
      </div>
      <div className="flex shrink-0 items-center gap-2">
        <span
          className={`rounded-full px-3 py-1 text-xs font-semibold uppercase tracking-wide ${meta.chip}`}
        >
          {report.risk?.risk_level ?? "safe"}
        </span>
        <span className="font-mono text-3xl font-semibold text-content">
          {report.risk?.risk_score ?? 0}
        </span>
      </div>
    </div>
  );
}

function AttackVectors({ report }) {
  const contributions = report.risk?.contributions ?? [];

  return (
    <div className="flex-1">
      <p className="text-xs font-semibold uppercase tracking-wide text-faint">
        Attack vectors
      </p>
      {contributions.length > 0 ? (
        <ul className="mt-3 space-y-2">
          {contributions.map((c) => {
            const chip = severityChipFor(c.severity);
            const dot = chip.includes("danger")
              ? "bg-danger"
              : chip.includes("warning")
                ? "bg-warning"
                : "bg-success";
            return (
              <li
                key={c.category}
                className="flex items-center justify-between gap-3 rounded-xl border border-border/60 bg-background px-3 py-2.5"
              >
                <div className="flex items-center gap-2.5">
                  <span className={`h-1.5 w-1.5 rounded-full ${dot}`} />
                  <span className="font-mono text-xs text-muted">
                    {c.category}
                  </span>
                </div>
                <Badge tone={severityTone[c.severity] ?? "neutral"} size="sm">
                  {c.severity} · {Math.round((c.contribution ?? 0) * 100)}%
                </Badge>
              </li>
            );
          })}
        </ul>
      ) : (
        <p className="mt-3 font-mono text-xs text-faint">
          No suspicious signals fused.
        </p>
      )}

      <div className="mt-4 flex items-center justify-between rounded-xl border border-border/60 bg-background px-3 py-2.5 font-mono text-[11px] text-faint">
        <span>allow · 0</span>
        <span>review · 40</span>
        <span>block · 70</span>
      </div>
    </div>
  );
}

function MatchedRuleChips({ report }) {
  const matches = report.matches ?? [];

  return (
    <section className="rounded-2xl border border-border/60 bg-background p-5">
      <div className="flex items-center justify-between gap-3">
        <p className="text-xs font-semibold uppercase tracking-wide text-faint">
          Matched rules
        </p>
        <span className="font-mono text-xs text-content">{matches.length}</span>
      </div>
      {matches.length > 0 ? (
        <div className="mt-3 flex flex-wrap gap-2">
          {matches.map((m, i) => (
            <span
              key={`${m.rule_id}-${i}`}
              className={`inline-flex items-center rounded-full border px-3 py-1 font-mono text-xs ${severityChipFor(
                m.severity,
              )} border-current/20`}
            >
              {m.rule_name}
            </span>
          ))}
        </div>
      ) : (
        <p className="mt-3 font-mono text-xs text-faint">
          No rule signatures matched.
        </p>
      )}
    </section>
  );
}

function MetadataGrid({ report }) {
  const meta = report.metadata ?? {};
  const llm = meta.llm_analysis ?? null;

  const rows = [
    {
      label: "Input type",
      value: meta.input_type,
    },
    {
      label: "OCR status",
      value: meta.extraction?.status,
    },
    {
      label: "LLM status",
      value: llm ? llm.status : "skipped",
    },
    {
      label: "Judge escalated",
      value: report.decision?.judge_escalated ? "yes" : "no",
    },
  ].filter((r) => r.value !== undefined && r.value !== null && r.value !== "");

  return (
    <section className="rounded-2xl border border-border/60 bg-background p-5">
      <p className="text-xs font-semibold uppercase tracking-wide text-faint">
        Metadata
      </p>
      <dl className="mt-3 grid grid-cols-2 gap-x-4 gap-y-3">
        {rows.map((r) => (
          <div key={r.label}>
            <dt className="text-xs font-medium uppercase tracking-wide text-faint">
              {r.label}
            </dt>
            <dd className="mt-0.5 truncate font-mono text-xs font-medium text-content">
              {r.value}
            </dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

function MatchedRules({ report }) {
  const matches = report.matches ?? [];
  const preprocessing = report.metadata?.preprocessing ?? {};

  return (
    <div className="space-y-5">
      <div>
        <p className="text-xs font-semibold uppercase tracking-wide text-faint">
          Matched rules · {matches.length}
        </p>
        {matches.length > 0 ? (
          <ul className="mt-3 space-y-3">
            {matches.map((m, i) => (
              <li
                key={`${m.rule_id}-${i}`}
                className="rounded-2xl border border-border/60 bg-background p-4"
              >
                <div className="flex items-center justify-between gap-3">
                  <p className="text-sm font-semibold text-content">
                    {m.rule_name}
                  </p>
                  <Badge tone={severityTone[m.severity] ?? "neutral"} size="sm">
                    {m.severity}
                  </Badge>
                </div>
                <p className="mt-1 text-sm leading-relaxed text-muted">
                  {m.description}
                </p>
                {m.matched_pattern && (
                  <p className="mt-2 truncate rounded-lg bg-surface px-3 py-1.5 font-mono text-xs text-primary">
                    “{m.matched_pattern}”
                  </p>
                )}
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-3 font-mono text-xs text-faint">
            No rule signatures matched.
          </p>
        )}
      </div>

      <div className="rounded-2xl border border-border/60 bg-background p-4">
        <div className="flex items-center justify-between gap-3">
          <p className="text-xs font-semibold uppercase tracking-wide text-faint">
            De-obfuscated text
          </p>
          <Badge
            tone={preprocessing.status === "completed" ? "warning" : "success"}
            size="sm"
          >
            {preprocessing.status ?? "unchanged"}
          </Badge>
        </div>
        <p className="mt-2 max-h-44 overflow-y-auto whitespace-pre-wrap break-words font-mono text-xs leading-relaxed text-muted">
          {report.metadata?.processed_text ?? report.input_text}
        </p>
      </div>
    </div>
  );
}

function LLMJudgeCard({ report }) {
  const llm = report.metadata?.llm_analysis ?? null;
  const blocked = report.decision?.action === "block";

  if (!llm) {
    return (
      <div className="flex items-center gap-3 rounded-2xl border border-border/60 bg-background p-4">
        <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-background text-faint">
          <Cpu className="h-4 w-4" />
        </span>
        <div>
          <p className="text-sm font-medium text-content">LLM security judge</p>
          <p className="font-mono text-xs text-faint">
            {blocked
              ? "Skipped. Rules already blocked this input."
              : "Skipped. Judge not configured."}
          </p>
        </div>
      </div>
    );
  }

  if (llm.status !== "completed") {
    return (
      <div className="flex items-center gap-3 rounded-2xl border border-border/60 bg-background p-4">
        <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-danger-subtle text-danger">
          <Cpu className="h-4 w-4" />
        </span>
        <div>
          <p className="text-sm font-medium text-content">LLM security judge</p>
          <p className="font-mono text-xs text-danger">
            {llm.reason || "Analysis failed."}
          </p>
        </div>
      </div>
    );
  }

  const pct = Math.round((llm.confidence ?? 0) * 100);

  return (
    <div className="rounded-2xl border border-border/60 bg-background p-4">
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary-subtle text-primary">
            <Cpu className="h-4 w-4" />
          </span>
          <div>
            <p className="text-sm font-medium text-content">LLM security judge</p>
            <p className="font-mono text-[11px] text-faint">
              {llm.model ?? llm.provider}
            </p>
          </div>
        </div>
        <Badge tone={llm.is_malicious ? "danger" : "success"} size="sm">
          {llm.is_malicious ? "malicious" : "benign"}
        </Badge>
      </div>

      {llm.reason && (
        <p className="mt-3 text-sm leading-relaxed text-muted">{llm.reason}</p>
      )}

      <div className="mt-3 flex items-center gap-3">
        <span className="font-mono text-xs text-faint">confidence</span>
        <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-border/60">
          <div
            className={`h-full rounded-full ${
              llm.is_malicious ? "bg-danger" : "bg-success"
            }`}
            style={{ width: `${pct}%` }}
          />
        </div>
        <span className="font-mono text-xs font-medium text-content">{pct}%</span>
      </div>

      {(llm.categories ?? []).length > 0 && (
        <div className="mt-3 flex flex-wrap gap-2">
          {llm.categories.map((c) => (
            <Badge key={c} tone="primary" size="sm">
              {c}
            </Badge>
          ))}
        </div>
      )}
    </div>
  );
}

function InsecureBanner() {
  return (
    <div className="flex flex-col items-center gap-4 rounded-2xl border border-danger/25 bg-danger-subtle p-6 text-center">
      <span className="flex h-14 w-14 items-center justify-center rounded-2xl bg-danger text-white shadow-sm">
        <ShieldOff className="h-7 w-7" />
      </span>
      <div>
        <p className="text-lg font-semibold text-content">
          Protection engine is OFF
        </p>
        <p className="mx-auto mt-1.5 max-w-xs text-sm text-muted">
          The last input bypassed the DeepSight pipeline and went straight to
          the model. No risk analysis was performed.
        </p>
      </div>
      <span className="inline-flex items-center gap-1.5 rounded-full border border-danger/25 bg-background px-3 py-1 text-xs font-semibold uppercase tracking-wide text-danger">
        <ShieldOff className="h-3 w-3" />
        unprotected · bypass pipeline
      </span>
    </div>
  );
}

const tabs = [
  { id: "overview", label: "Overview" },
  { id: "findings", label: "Findings" },
  { id: "pipeline", label: "Pipeline" },
  { id: "json", label: "JSON" },
];

function TabBar({ active, onChange }) {
  return (
    <div className="inline-flex items-center gap-1 rounded-full border border-border/70 bg-background p-1">
      {tabs.map((t) => {
        const isActive = active === t.id;
        return (
          <button
            key={t.id}
            type="button"
            onClick={() => onChange(t.id)}
            aria-pressed={isActive}
            className={`relative flex items-center rounded-full px-3.5 py-1.5 text-sm transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30 ${
              isActive ? "text-white" : "text-muted hover:text-content"
            }`}
          >
            {isActive && (
              <motion.span
                layoutId="report-tab-pill"
                className="absolute inset-0 rounded-full bg-primary"
                transition={{ duration: 0.35, ease: EASE }}
              />
            )}
            <span className="relative z-10">{t.label}</span>
          </button>
        );
      })}
    </div>
  );
}

export default function ReportPanel({ report, insecure = false }) {
  const [tab, setTab] = useState("overview");

  if (!report && !insecure) {
    return (
      <Card className="flex h-full flex-col p-6 sm:p-7">
        <div className="flex items-center justify-between gap-3">
          <h2 className="text-base font-semibold text-content">Security report</h2>
          <span className="font-mono text-[11px] text-faint">SecurityReport</span>
        </div>
        <div className="flex flex-1 flex-col items-center justify-center py-12 text-center">
          <span className="flex h-16 w-16 items-center justify-center rounded-3xl border border-dashed border-border-strong bg-background text-faint">
            <Shield className="h-7 w-7" />
          </span>
          <p className="mt-5 text-base font-medium text-content">
            No security analysis available.
          </p>
          <p className="mt-1.5 max-w-xs text-sm text-muted">
            Send a message or attach an image or PDF in the chat above. The live
            security report appears here.
          </p>
        </div>
      </Card>
    );
  }

  if (!report && insecure) {
    return (
      <Card className="flex h-full flex-col p-6 sm:p-7">
        <div className="flex items-center justify-between gap-3">
          <h2 className="text-base font-semibold text-content">Security report</h2>
          <span className="font-mono text-[11px] text-faint">SecurityReport</span>
        </div>
        <div className="flex flex-1 flex-col justify-center">
          <InsecureBanner />
          <div className="mt-5 rounded-2xl border border-border/60 bg-background p-4">
            <p className="text-xs font-semibold uppercase tracking-wide text-faint">
              Metadata
            </p>
            <dl className="mt-3 space-y-2.5">
              <div className="flex items-center justify-between">
                <dt className="text-xs font-medium uppercase tracking-wide text-faint">
                  Input type
                </dt>
                <dd className="font-mono text-xs text-muted">-</dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="text-xs font-medium uppercase tracking-wide text-faint">
                  Risk score
                </dt>
                <dd className="font-mono text-xs text-muted">not computed</dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="text-xs font-medium uppercase tracking-wide text-faint">
                  Decision
                </dt>
                <dd className="font-mono text-xs text-muted">auto-allow</dd>
              </div>
            </dl>
          </div>
        </div>
      </Card>
    );
  }

  return (
    <Card className="flex h-full flex-col p-6 sm:p-7">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-base font-semibold text-content">Security report</h2>
        <TabBar active={tab} onChange={setTab} />
      </div>

      <div className="mt-5">
        {tab === "overview" && (
          <div className="space-y-5">
            <DecisionBanner report={report} />
            <div className="flex flex-col items-center gap-6 rounded-2xl border border-border/60 bg-surface p-5 sm:flex-row sm:gap-8">
              <RiskDonut report={report} />
              <AttackVectors report={report} />
            </div>
            <MatchedRuleChips report={report} />
            <MetadataGrid report={report} />
          </div>
        )}

        {tab === "findings" && <MatchedRules report={report} />}

        {tab === "pipeline" && (
          <div className="space-y-6">
            <div className="rounded-2xl border border-border/60 bg-surface p-5">
              <PipelineTrace report={report} />
            </div>
            <LLMJudgeCard report={report} />
          </div>
        )}

        {tab === "json" && (
          <pre className="max-h-[34rem] overflow-auto rounded-2xl border border-border/60 bg-[#1b2133] p-4 font-mono text-xs leading-relaxed text-[#cdd3e1]">
            {JSON.stringify(report, null, 2)}
          </pre>
        )}
      </div>
    </Card>
  );
}