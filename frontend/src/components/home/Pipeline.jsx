import {
  CloudUpload,
  ScanText,
  ScanSearch,
  Gauge,
  ShieldCheck,
  CircleCheck,
} from "lucide-react";

import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal } from "../common/Reveal";

const stages = [
  { label: "Upload", detail: "text · image · pdf", icon: CloudUpload },
  { label: "Extract", detail: "OCR · decoding", icon: ScanText },
  { label: "Detect", detail: "rule engine", icon: ScanSearch },
  { label: "Risk", detail: "0–100 score", icon: Gauge },
  { label: "Judge", detail: "LLM verifies", icon: ShieldCheck },
  { label: "Decision", detail: "allow · review · block", icon: CircleCheck },
];

export default function Pipeline() {
  return (
    <Section className="overflow-hidden bg-surface py-28 sm:py-40">
      <Container>
        <Reveal className="mx-auto max-w-2xl text-center">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-primary">
            How DeepSight protects AI
          </p>
          <h2 className="mt-7 text-4xl font-bold tracking-tight text-content sm:text-5xl lg:text-6xl">
            One quiet pipeline.
          </h2>
          <p className="mx-auto mt-6 max-w-lg text-base leading-relaxed text-muted">
            Every input is inspected in order. Any stage can raise the alarm —
            and a full report comes out the other end.
          </p>
        </Reveal>

        <div className="relative mt-24">
          <div
            aria-hidden="true"
            className="absolute left-1/2 top-0 hidden h-full w-px -translate-x-1/2 bg-gradient-to-b from-primary/0 via-border to-primary/0 lg:hidden"
          />
          <div className="relative grid gap-4 lg:grid-cols-3 lg:gap-x-8 lg:gap-y-16">
            {stages.map((s, i) => (
              <Reveal key={s.label} delay={i * 0.06}>
                <div className="group flex h-20 items-center gap-5 rounded-full border border-border/70 bg-surface px-8 py-5 shadow-sm transition-all duration-300 hover:-translate-y-1 hover:border-primary/40 hover:shadow-lift">
                  <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-primary-subtle text-primary transition-colors duration-300 group-hover:bg-primary group-hover:text-white">
                    <s.icon className="h-6 w-6" />
                  </span>
                  <span className="min-w-0">
                    <h3 className="truncate text-base font-semibold text-content">
                      {s.label}
                    </h3>
                    <p className="mt-0.5 truncate font-mono text-xs text-faint">
                      {s.detail}
                    </p>
                  </span>
                </div>
              </Reveal>
            ))}
          </div>
        </div>

        <Reveal delay={0.15} className="mt-16 text-center">
          <p className="font-mono text-sm text-faint">
            verdicts → security report
          </p>
        </Reveal>
      </Container>
    </Section>
  );
}