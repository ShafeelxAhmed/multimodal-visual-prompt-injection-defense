export default function Loading({ label = "Thinking…" }) {
  return (
    <div className="flex items-center gap-2.5 text-sm text-muted">
      <span
        aria-hidden="true"
        className="h-4 w-4 animate-spin rounded-full border-2 border-border border-t-primary"
      />
      <span>{label}</span>
    </div>
  );
}