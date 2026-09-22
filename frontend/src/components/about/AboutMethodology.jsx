import { Fragment } from "react";

import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal } from "../common/Reveal";
import AboutSectionHead from "./AboutSectionHead";

const flow = [
  "Extraction",
  "Preprocessing",
  "Rule Engine",
  "Risk Engine",
  "LLM Judge",
  "Decision",
];

const stages = [
  {
    n: "1.",
    title: "Multimodal extraction",
    detail:
      "Text is pulled from whatever the input is, including plain text, image pixels via EasyOCR and OpenCV, PDF layers, or QR codes. Each modality returns a normalized extraction result so the rest of the pipeline sees one shape of input.",
  },
  {
    n: "2.",
    title: "De-obfuscation and normalization",
    detail:
      "Extracted text is normalized to defeat formatting-based evasion: zero-width characters are removed and Unicode, Base64, URL and HTML-entity encodings are decoded. A payload that only survives as an encoding trick stops being hidden.",
  },
  {
    n: "3.",
    title: "Signature rule engine",
    detail:
      "The normalized text is matched against five active rule families: ignore-previous, instruction override, role override, system-prompt disclosure and data exfiltration. Every hit records a rule id, severity and the exact matched pattern.",
  },
  {
    n: "4.",
    title: "Probabilistic risk scoring",
    detail:
      "Matches are de-duplicated per attack category, then each category is treated as an independent indicator of malice and fused with a probabilistic OR (p_fused = 1 − Π(1 − p_c)). Severities map to weights (low 20, medium 40, high 70, critical 90) and the fused score maps to safe / low / medium / high / critical.",
  },
  {
    n: "5.",
    title: "LLM security judge",
    detail:
      "When the rule decision is not an outright block, a Gemini classifier reviews the processed text for attacks no signature matches. Escalation is strictly one-directional (allow to review to block) and a rule-based block is never downgraded.",
  },
  {
    n: "6.",
    title: "Decision and reporting",
    detail:
      "The pipeline emits allow / review / block with a reason, plus a structured SecurityReport: matches, risk score with per-category contributions, decision, escalation flag and full metadata for audit and downstream logging.",
  },
];

const fusionExamples = [
  { inputs: "2 medium", score: "64" },
  { inputs: "high + medium", score: "82" },
  { inputs: "2 high", score: "91 (critical)" },
  { inputs: "high + critical", score: "97" },
  { inputs: "3 low", score: "49 (medium)" },
];

export default function AboutMethodology() {
  return (
    <Section className="bg-surface py-24 sm:py-28">
      <div id="methodology">
        <Container className="max-w-3xl">
          <Reveal>
            <AboutSectionHead
              label="Methodology"
              title="A pipeline that explains its verdicts."
              lead="Every input runs the same six stages in order. Any stage can raise the alarm, and a full report comes out the other end."
            />
          </Reveal>

          <Reveal className="mt-10">
            <div className="overflow-x-auto rounded-2xl border border-border/70 bg-surface p-6 font-mono text-xs sm:p-7">
              <div className="flex flex-wrap items-center gap-x-2.5 gap-y-2 text-muted">
                <span className="rounded-md border border-border/70 bg-background px-2.5 py-1.5">
                  client
                </span>
                <span className="text-faint">→</span>
                <span className="rounded-md border border-border/70 bg-background px-2.5 py-1.5">
                  fastapi
                </span>
                <span className="text-faint">→</span>
                <span className="rounded-md border border-border/70 bg-background px-2.5 py-1.5">
                  security pipeline
                </span>
              </div>

              <div className="my-4 flex items-center gap-2.5">
                <span className="h-px flex-1 bg-border" />
                <span className="text-[10px] uppercase tracking-widest text-faint">
                  stage order
                </span>
                <span className="h-px flex-1 bg-border" />
              </div>

              <div className="flex flex-wrap items-center gap-x-2.5 gap-y-2">
                {flow.map((f, i) => (
                  <Fragment key={f}>
                    {i > 0 && <span className="text-faint">→</span>}
                    <span className="rounded-lg border border-primary/20 bg-primary-subtle/70 px-2.5 py-1.5 font-medium text-content">
                      {f}
                    </span>
                  </Fragment>
                ))}
              </div>

              <div className="mt-4 flex flex-wrap items-center gap-x-2.5 gap-y-2 text-muted">
                <span className="text-faint">→</span>
                <span className="rounded-md border border-border/70 bg-background px-2.5 py-1.5">
                  securityreport
                </span>
              </div>
            </div>
          </Reveal>

          <Reveal className="mt-16">
            <p className="font-mono text-[11px] uppercase tracking-[0.25em] text-faint">
              Stage detail
            </p>
            <ol className="mt-5 space-y-9">
              {stages.map((s) => (
                <li
                  key={s.n}
                  className="grid gap-3 border-b border-border/60 pb-9 last:border-0 last:pb-0 md:grid-cols-[4rem_1fr]"
                >
                  <span className="font-mono text-sm font-semibold text-primary/60">
                    {s.n}
                  </span>
                  <div>
                    <h3 className="text-lg font-semibold text-content">
                      {s.title}
                    </h3>
                    <p className="mt-2 text-base leading-relaxed text-muted">
                      {s.detail}
                    </p>
                  </div>
                </li>
              ))}
            </ol>
          </Reveal>

          <Reveal className="mt-16">
            <h3 className="text-xl font-semibold text-content">
              Why probabilistic fusion?
            </h3>
            <p className="mt-3 text-base leading-relaxed text-muted">
              A plain max-severity score would treat a coordinated
              multi-vector attack as no worse than its strongest single
              signal. Fusing independent categories with a probabilistic OR
              escalates exactly those coordinated attacks:
            </p>
            <div className="mt-6 overflow-x-auto rounded-2xl border border-border/70">
              <table className="w-full min-w-[360px] text-sm">
                <thead>
                  <tr className="border-b border-border/70 bg-surface font-mono text-[11px] uppercase tracking-wider text-faint">
                    <th className="px-5 py-3 text-left font-medium">
                      detected categories
                    </th>
                    <th className="px-5 py-3 text-right font-medium">
                      fused score
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-surface">
                  {fusionExamples.map((ex) => (
                    <tr
                      key={ex.inputs}
                      className="border-b border-border/50 last:border-0"
                    >
                      <td className="px-5 py-3 text-muted">{ex.inputs}</td>
                      <td className="px-5 py-3 text-right font-mono text-content">
                        {ex.score}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="mt-4 font-mono text-xs text-faint">
              decision thresholds → 0–39 allow · 40–69 review · 70–100 block
            </p>
          </Reveal>
        </Container>
      </div>
    </Section>
  );
}