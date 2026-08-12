import {
  FiActivity,
  FiCheckCircle,
  FiEye,
  FiAlertTriangle,
} from "react-icons/fi";

import Card from "../common/Card";
import Loading from "../common/Loading";
import ErrorMessage from "../common/ErrorMessage";
import CountUp from "./CountUp";

const pct = (value, total) =>
  total > 0 ? Math.round((value / total) * 100) : 0;

function TotalCard({ total, safe, review, blocked, className }) {
  return (
    <Card className={`flex flex-col p-6 sm:p-7 ${className}`}>
      <div className="flex items-center justify-between gap-3">
        <p className="text-sm text-muted">Total scans</p>
        <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-primary-subtle text-primary">
          <FiActivity className="h-5 w-5" />
        </span>
      </div>

      <CountUp
        to={total}
        className="mt-4 font-mono text-5xl font-semibold leading-none tracking-tight text-content"
      />
      <p className="mt-2 font-mono text-xs text-faint">inputs analyzed</p>

      <div className="mt-5 flex h-2 overflow-hidden rounded-full bg-border/50">
        <span
          style={{ width: `${pct(safe, total)}%` }}
          className="bg-success"
        />
        <span
          style={{ width: `${pct(review, total)}%` }}
          className="bg-warning"
        />
        <span
          style={{ width: `${pct(blocked, total)}%` }}
          className="bg-danger"
        />
      </div>
      <div className="mt-2 flex justify-between font-mono text-[11px] text-faint">
        <span>{safe} safe</span>
        <span>{review} review</span>
        <span>{blocked} blocked</span>
      </div>
    </Card>
  );
}

function MiniStat({ label, value, note, icon: Icon, chip, className }) {
  return (
    <Card className={`flex flex-col p-6 sm:p-7 ${className}`}>
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-sm text-muted">{label}</p>
          <CountUp
            to={value}
            className="mt-2 block font-mono text-4xl font-semibold leading-none text-content"
          />
          <p className="mt-2 font-mono text-xs text-faint">{note}</p>
        </div>
        <span
          className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl ${chip}`}
        >
          <Icon className="h-5 w-5" />
        </span>
      </div>
    </Card>
  );
}

export default function StatisticsCards({ totals = null, loading = true, error = null }) {
  if (error) {
    return (
      <Card className="col-span-12 p-6">
        <ErrorMessage message="Unable to load dashboard statistics. Is the backend running?" />
      </Card>
    );
  }

  if (loading || !totals) {
    return (
      <Card className="col-span-12 p-6">
        <Loading label="Loading statistics…" />
      </Card>
    );
  }

  return (
    <>
      <TotalCard
        total={totals.totalScans}
        safe={totals.safe}
        review={totals.review}
        blocked={totals.blocked}
        className="col-span-12 md:col-span-6 lg:col-span-4"
      />
      <MiniStat
        label="Safe"
        value={totals.safe}
        note={`${pct(totals.safe, totals.totalScans)}% allowed`}
        icon={FiCheckCircle}
        chip="bg-success-subtle text-success"
        className="col-span-6 md:col-span-6 lg:col-span-3"
      />
      <MiniStat
        label="Blocked"
        value={totals.blocked}
        note="blocked at the gate"
        icon={FiAlertTriangle}
        chip="bg-danger-subtle text-danger"
        className="col-span-6 md:col-span-6 lg:col-span-2"
      />
      <MiniStat
        label="Review"
        value={totals.review}
        note="awaiting review"
        icon={FiEye}
        chip="bg-warning-subtle text-warning"
        className="col-span-12 md:col-span-6 lg:col-span-3"
      />
    </>
  );
}