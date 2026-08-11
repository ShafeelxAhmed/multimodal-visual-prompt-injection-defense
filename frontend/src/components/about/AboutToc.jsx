import Container from "../common/Container";

const links = [
  { label: "Problem", href: "#problem" },
  { label: "Methodology", href: "#methodology" },
  { label: "Results", href: "#results" },
  { label: "Roadmap", href: "#roadmap" },
];

export default function AboutToc() {
  return (
    <div className="border-y border-border/70 bg-surface/60">
      <Container className="max-w-3xl">
        <nav className="flex flex-wrap items-center gap-x-6 gap-y-2 py-4">
          <span className="font-mono text-[11px] uppercase tracking-[0.25em] text-faint">
            Contents
          </span>
          {links.map((l) => (
            <a
              key={l.href}
              href={l.href}
              className="text-sm text-muted underline decoration-border-strong decoration-1 underline-offset-4 transition-colors hover:text-primary"
            >
              {l.label}
            </a>
          ))}
        </nav>
      </Container>
    </div>
  );
}