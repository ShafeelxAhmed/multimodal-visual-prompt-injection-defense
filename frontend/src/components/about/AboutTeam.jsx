import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal } from "../common/Reveal";
import AboutSectionHead from "./AboutSectionHead";

const team = [
  {
    name: "Ahmed Shafeel",
    role: "Backend lead & security architect",
    initials: "AS",
    items: [
      "security pipeline architecture",
      "rule engine",
      "risk engine",
      "decision engine",
      "SecurityReport schema",
      "scan API",
    ],
  },
  {
    name: "Ashaya A K",
    role: "OCR & document processing engineer",
    initials: "AA",
    items: [
      "OCR extraction",
      "PDF extraction",
      "QR extraction",
      "text preprocessing",
      "unicode & encoding normalization",
      "preprocessing tests",
    ],
  },
  {
    name: "Sameeksha Uday Shetty",
    role: "AI security engineer",
    initials: "SU",
    items: [
      "Gemini integration",
      "LLM security judge",
      "confidence scoring",
      "security prompt design",
      "LLM failure handling",
    ],
  },
  {
    name: "Mohammed Aimaan Afzal",
    role: "Frontend & integration engineer",
    initials: "MA",
    items: [
      "React frontend",
      "security scan UI",
      "chat demo",
      "dashboard views",
      "backend API integration",
    ],
  },
];

export default function AboutTeam() {
  return (
    <Section className="bg-surface py-24 sm:py-28">
      <div id="team">
        <Container className="max-w-3xl">
          <Reveal>
            <AboutSectionHead
              label="Team"
              title="Four engineers, one pipeline."
              lead="Ownership follows the architecture: security core, extraction layer, LLM judge and frontend integration each have a single accountable engineer."
            />
          </Reveal>

          <div className="mt-12">
            {team.map((m, i) => (
              <Reveal key={m.name} delay={i * 0.05}>
                <div className="grid gap-4 border-b border-border/60 py-7 first:pt-0 last:border-0 last:pb-0 md:grid-cols-[16rem_1fr]">
                  <div className="flex items-center gap-4">
                    <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-primary-subtle font-mono text-xs font-bold text-primary">
                      {m.initials}
                    </span>
                    <div>
                      <h3 className="text-base font-semibold text-content">
                        {m.name}
                      </h3>
                      <p className="mt-0.5 font-mono text-xs text-faint">
                        {m.role}
                      </p>
                    </div>
                  </div>
                  <ul className="flex flex-wrap content-start gap-1.5 md:pt-0.5">
                    {m.items.map((item) => (
                      <li
                        key={item}
                        className="rounded-full border border-border/70 bg-surface px-3 py-1 font-mono text-xs text-muted"
                      >
                        {item}
                      </li>
                    ))}
                  </ul>
                </div>
              </Reveal>
            ))}
          </div>
        </Container>
      </div>
    </Section>
  );
}