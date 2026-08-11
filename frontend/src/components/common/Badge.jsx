const toneClasses = {
  neutral:
    "bg-background text-muted border-border",
  primary:
    "bg-primary-subtle text-primary border-primary/20",
  success:
    "bg-success-subtle text-success border-success/20",
  warning:
    "bg-warning-subtle text-warning border-warning/20",
  danger:
    "bg-danger-subtle text-danger border-danger/20",
};

const sizeClasses = {
  sm: "px-2 py-0.5 text-xs",
  md: "px-2.5 py-1 text-xs",
};

export default function Badge({
  children,
  tone = "neutral",
  size = "md",
  className = "",
}) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border font-medium ${toneClasses[tone]} ${sizeClasses[size]} ${className}`}
    >
      {children}
    </span>
  );
}