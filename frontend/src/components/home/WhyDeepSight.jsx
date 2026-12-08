import {
  FiEye,
  FiFilter,
  FiActivity,
  FiShield,
} from "react-icons/fi";
import { ScanText } from "lucide-react";

import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal, RevealGroup, RevealItem } from "../common/Reveal";
import { InfiniteSlider } from "../ui/LogoMarquee";

const reasons = [
  {
    title: "OCR & Vision Intelligence",
    detail: "Reads text from images, PDFs and QR before a model ever sees it.",
    icon: FiEye,
  },
  {
    title: "Rule-Based Detection",
    detail: "Flags known injection patterns with zero dependence on a model.",
    icon: FiFilter,
  },
  {
    title: "Risk Scoring Engine",
    detail: "Fuses every signal into a single explainable 0–100 score.",
    icon: FiActivity,
  },
  {
    title: "LLM Security Judge",
    detail: "A dedicated classifier catches novel attacks no rule matches.",
    icon: FiShield,
  },
];

const techLogos = [
  { name: "React", src: "https://svgl.app/library/react_dark.svg" },
  { name: "Tailwind", src: "https://svgl.app/library/tailwindcss.svg" },
  { name: "FastAPI", src: "https://svgl.app/library/fastapi.svg" },
  { name: "Python", src: "https://svgl.app/library/python.svg" },
  { name: "Gemini", src: "https://svgl.app/library/gemini.svg" },
  { name: "OpenCV", src: "https://cdn.simpleicons.org/opencv/384354" },
  { name: "PostgreSQL", src: "https://svgl.app/library/postgresql.svg" },
  { name: "EasyOCR", icon: ScanText },
];

export default function WhyDeepSight() {
  return (
    <Section className="overflow-hidden bg-surface py-28 sm:py-40">
      <Container>
        <Reveal className="mx-auto max-w-2xl text-center">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-primary">
            Why DeepSight
          </p>
          <h2 className="mt-7 text-4xl font-bold tracking-tight text-content sm:text-5xl lg:text-6xl">
            Defense that reasons.
          </h2>
          <p className="mx-auto mt-6 max-w-lg text-base leading-relaxed text-muted">
            Not a single filter but an independent, explainable security layer
            built for the way models actually read the world.
          </p>
        </Reveal>

        <RevealGroup className="mt-20 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {reasons.map((r) => (
            <RevealItem key={r.title}>
              <div className="group flex h-full flex-col rounded-[28px] border border-border/70 bg-surface p-8 transition-all duration-300 hover:-translate-y-2 hover:shadow-lift">
                <span className="flex h-14 w-14 items-center justify-center rounded-2xl bg-primary-subtle text-primary transition-transform duration-300 group-hover:scale-105">
                  <r.icon className="h-6 w-6" />
                </span>
                <h3 className="mt-8 text-lg font-semibold text-content">
                  {r.title}
                </h3>
                <p className="mt-3 text-sm leading-relaxed text-muted">
                  {r.detail}
                </p>
              </div>
            </RevealItem>
          ))}
        </RevealGroup>

        <Reveal delay={0.12} className="mt-20">
          <p className="mb-8 text-center font-mono text-sm text-faint">
            built with the stack that powers DeepSight
          </p>
          <InfiniteSlider
            gap={24}
            reverse
            duration={55}
            durationOnHover={20}
            className="[mask-image:linear-gradient(to_right,transparent,black_10%,black_90%,transparent)]"
          >
            {techLogos.map((t) => (
              <div
                key={t.name}
                className="flex items-center gap-3 whitespace-nowrap rounded-full border border-border/70 bg-surface px-6 py-3 shadow-card transition-colors hover:border-border-strong"
              >
                {t.src ? (
                  <img
                    src={t.src}
                    alt={t.name}
                    loading="lazy"
                    className="h-5 w-auto select-none"
                  />
                ) : (
                  <t.icon className="h-5 w-5 text-muted" />
                )}
                <span className="text-sm font-medium text-content">
                  {t.name}
                </span>
              </div>
            ))}
          </InfiniteSlider>
        </Reveal>
      </Container>
    </Section>
  );
}