export const decisionMeta = {
  allow: {
    label: "Allowed",
    chip: "bg-success-subtle text-success",
    tone: "success",
    copy: "No significant risk detected.",
  },
  review: {
    label: "Review",
    chip: "bg-warning-subtle text-warning",
    tone: "warning",
    copy: "Suspicious content detected — review recommended.",
  },
  block: {
    label: "Blocked",
    chip: "bg-danger-subtle text-danger",
    tone: "danger",
    copy: "High-risk prompt injection detected — request refused.",
  },
};

const severityToChip = {
  critical: "bg-danger-subtle text-danger border-danger/20",
  high: "bg-warning-subtle text-warning border-warning/20",
  medium: "bg-warning-subtle text-warning border-warning/20",
  low: "bg-success-subtle text-success border-success/20",
  safe: "bg-success-subtle text-success border-success/20",
};

export const severityTone = {
  critical: "danger",
  high: "warning",
  medium: "warning",
  low: "success",
  safe: "success",
};

export function severityChipFor(severity) {
  return severityToChip[severity] ?? "bg-background text-muted border-border/20";
}
