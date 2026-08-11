import { useEffect, useRef, useState } from "react";
import { Bot, Check, ChevronDown, FileText } from "lucide-react";

const AGENTS = [
  {
    id: "general",
    name: "General LLM",
    description: "General-purpose AI assistant.",
    icon: Bot,
  },
  {
    id: "resume",
    name: "Resume Agent",
    description: "Resume analysis and optimization assistant.",
    icon: FileText,
  },
];

export default function AgentSelector({ agent, setAgent }) {
  const [open, setOpen] = useState(false);
  const rootRef = useRef(null);

  const current = AGENTS.find((a) => a.id === agent) ?? AGENTS[0];
  const CurrentIcon = current.icon;

  useEffect(() => {
    function onPointerDown(e) {
      if (rootRef.current && !rootRef.current.contains(e.target)) {
        setOpen(false);
      }
    }

    function onKeyDown(e) {
      if (e.key === "Escape") setOpen(false);
    }

    document.addEventListener("pointerdown", onPointerDown);
    document.addEventListener("keydown", onKeyDown);

    return () => {
      document.removeEventListener("pointerdown", onPointerDown);
      document.removeEventListener("keydown", onKeyDown);
    };
  }, []);

  return (
    <div ref={rootRef} className="relative">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-haspopup="listbox"
        aria-expanded={open}
        className="inline-flex items-center gap-2.5 rounded-2xl border border-border/80 bg-background px-4 py-2.5 text-sm font-medium text-content transition-colors hover:border-primary/40 hover:bg-surface focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30"
      >
        <span className="flex h-6 w-6 items-center justify-center rounded-lg bg-primary-subtle text-primary">
          <CurrentIcon className="h-3.5 w-3.5" />
        </span>
        <span>{current.name}</span>
        <ChevronDown
          className={`h-4 w-4 text-faint transition-transform duration-200 ${
            open ? "rotate-180" : ""
          }`}
        />
      </button>

      {open && (
        <div
          role="listbox"
          className="absolute left-0 top-full z-30 mt-2 w-72 overflow-hidden rounded-2xl border border-border/80 bg-surface-solid p-1.5 shadow-lift"
        >
          {AGENTS.map((a) => {
            const Icon = a.icon;
            const active = a.id === agent;
            return (
              <button
                key={a.id}
                type="button"
                role="option"
                aria-selected={active}
                onClick={() => {
                  setAgent(a.id);
                  setOpen(false);
                }}
                className={`flex w-full items-start gap-3 rounded-xl px-3 py-2.5 text-left transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30 ${
                  active ? "bg-primary-subtle" : "hover:bg-background"
                }`}
              >
                <span
                  className={`mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg ${
                    active
                      ? "bg-primary text-white"
                      : "bg-background text-primary"
                  }`}
                >
                  <Icon className="h-4 w-4" />
                </span>
                <span className="min-w-0 flex-1">
                  <span className="block text-sm font-medium text-content">
                    {a.name}
                  </span>
                  <span className="mt-0.5 block text-xs text-muted">
                    {a.description}
                  </span>
                </span>
                {active && (
                  <Check className="mt-1 h-4 w-4 shrink-0 text-primary" />
                )}
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}