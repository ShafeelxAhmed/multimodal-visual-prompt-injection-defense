import { Rocket, Cloud, BarChart3, Plug } from "lucide-react";

import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal } from "../common/Reveal";
import AboutSectionHead from "./AboutSectionHead";

const roadmap = [
  {
    title: "More LLM providers",
    detail: "Extend the security judge beyond Gemini to other hosted and open-weight models.",
    icon: Rocket,
    stage: "planned",
  },
  {
    title: "Cloud deployment",
    detail: "Containerize the middleware and ship it as a gateway or sidecar.",
    icon: Cloud,
    stage: "planned",
  },
  {
    title: "Real-time monitoring",
    detail: "Live risk telemetry and a monitoring dashboard for production traffic.",
    icon: BarChart3,
    stage: "in progress",
  },
  {
    title: "Enterprise integrations",
    detail: "SIEM connectors and audit pipelines for SOC tooling and compliance.",
    icon: Plug,
    stage: "planned",
  },
];

export default function AboutRoadmap() {
  return (
    <Section className="py-24 sm:py-28">
      <div id="roadmap">
        <Container className="max-w-3xl">
          <Reveal>
            <AboutSectionHead
              label="Roadmap"
              title="Where the defense goes next."
              lead="The core pipeline is production-shaped; these are the directions we intend to push it."
            />
          </Reveal>

          <div className="mt-12 grid gap-4 sm:grid-cols-2">
            {roadmap.map((r, i) => (
              <Reveal key={r.title} delay={i * 0.04}>
                <div className="flex h-full flex-col rounded-2xl border border-border/70 bg-surface p-6">
                  <div className="flex items-center justify-between">
                    <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-primary-subtle text-primary">
                      <r.icon className="h-5 w-5" />
                    </span>
                    <span className="font-mono text-[10px] uppercase tracking-wider text-faint">
                      {r.stage}
                    </span>
                  </div>
                  <h3 className="mt-6 text-lg font-semibold text-content">
                    {r.title}
                  </h3>
                  <p className="mt-2 text-sm leading-relaxed text-muted">
                    {r.detail}
                  </p>
                </div>
              </Reveal>
            ))}
          </div>
        </Container>
      </div>
    </Section>
  );
}