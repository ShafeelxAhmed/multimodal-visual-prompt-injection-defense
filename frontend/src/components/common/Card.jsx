export default function Card({ children, className = "", hover = false }) {
  const hoverClasses = hover
    ? "transition-all duration-300 hover:-translate-y-1.5 hover:shadow-lift"
    : "";

  return (
    <div
      className={`rounded-3xl border border-border/70 bg-surface shadow-card ${hoverClasses} ${className}`}
    >
      {children}
    </div>
  );
}