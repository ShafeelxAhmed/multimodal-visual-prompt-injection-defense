const config = {
  allow: { label: "Allow", dot: "bg-success" },
  review: { label: "Review", dot: "bg-warning" },
  block: { label: "Block", dot: "bg-danger" },
};

export default function RiskPill({ action, className = "" }) {
  const key = String(action || "")
    .toLowerCase()
    .trim();

  if (!config[key]) return null;

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full bg-surface px-2 py-0.5 text-xs font-medium ring-1 ring-inset ring-border ${className}`}
    >
      <span
        aria-hidden="true"
        className={`h-1.5 w-1.5 rounded-full ${config[key].dot}`}
      />
      <span className="text-content">{config[key].label}</span>
    </span>
  );
}