export default function AboutSectionHead({ label, title, lead, className = "" }) {
  return (
    <div className={`max-w-2xl ${className}`}>
      <p className="font-mono text-xs uppercase tracking-[0.25em] text-primary">
        {label}
      </p>
      <h2 className="mt-4 text-3xl font-bold tracking-tight text-content sm:text-4xl">
        {title}
      </h2>
      {lead && (
        <p className="mt-4 text-base leading-relaxed text-muted">{lead}</p>
      )}
    </div>
  );
}