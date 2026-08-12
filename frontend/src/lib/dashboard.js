const WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

const INPUT_LABEL = {
  text: "Text",
  image: "Image",
  pdf: "PDF",
  qr: "QR",
};

function weekdayFromDate(dateStr) {
  const date = new Date(`${dateStr}T00:00:00`);
  if (Number.isNaN(date.getTime())) return dateStr;
  return WEEKDAYS[date.getDay()];
}

function timeFromISO(iso) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function relativeTime(iso) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";

  const diffSec = Math.round((Date.now() - date.getTime()) / 1000);

  if (diffSec < 60) return "just now";
  if (diffSec < 3600) return `${Math.floor(diffSec / 60)} min ago`;
  if (diffSec < 86400) return `${Math.floor(diffSec / 3600)} hr ago`;
  return `${Math.floor(diffSec / 86400)} d ago`;
}

export function toTotals(summary) {
  const totals = summary.totals ?? {};

  return {
    totalScans: totals.total_scans ?? 0,
    safe: totals.total_allowed ?? 0,
    review: totals.total_reviewed ?? 0,
    blocked: totals.total_blocked ?? 0,
  };
}

export function toRiskTrend(activity) {
  return (activity ?? []).map((point) => ({
    day: weekdayFromDate(point.date),
    risk: Math.round(point.risk ?? 0),
    blocked: point.blocked ?? 0,
  }));
}

function activityTitle(event) {
  const decision = event.decision ?? "allow";

  if (decision === "block") {
    return "High-risk injection blocked";
  }
  if (decision === "review") {
    return "Medium-risk prompt flagged";
  }
  return "Safe input processed";
}

function activityDetail(event) {
  const categories = (event.attack_categories ?? []).join(" · ");
  const source = event.source_name && event.source_name !== "text" ? event.source_name : null;

  return [categories, source].filter(Boolean).join(" · ") || (event.input_type ?? "text");
}

export function toActivity(recent) {
  return (recent ?? []).map((event) => ({
    id: event.id,
    type: event.decision ?? "allow",
    title: activityTitle(event),
    detail: activityDetail(event),
    time: relativeTime(event.created_at),
  }));
}

export function toHistory(items) {
  return (items ?? []).map((event) => ({
    id: event.id,
    time: timeFromISO(event.created_at),
    input: event.qr_detected ? INPUT_LABEL.qr : (INPUT_LABEL[event.input_type] ?? "Text"),
    risk: event.risk_level ?? "safe",
    decision: event.decision ?? "allow",
    rules: (event.attack_categories ?? []).join(", ") || "—",
  }));
}
