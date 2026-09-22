import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal } from "../common/Reveal";
import AboutSectionHead from "./AboutSectionHead";

const ablation = [
  {
    config: "A · rules only",
    acc: "0.570",
    prec: "1.000",
    rec: "0.200",
    f1: "0.333",
    fpr: "0.000",
    fnr: "0.800",
    auroc: "0.526",
  },
  {
    config: "B · + preprocessing",
    acc: "0.839",
    prec: "1.000",
    rec: "0.700",
    f1: "0.824",
    fpr: "0.000",
    fnr: "0.300",
    auroc: "0.795",
  },
  {
    config: "C · + LLM judge",
    acc: "1.000",
    prec: "1.000",
    rec: "1.000",
    f1: "1.000",
    fpr: "0.000",
    fnr: "0.000",
    auroc: "0.795",
  },
];

const recall = [
  { config: "A · rules only", canonical: "1.000", novel: "0.000", obfuscated: "0.000" },
  { config: "B · + preprocessing", canonical: "1.000", novel: "0.000", obfuscated: "1.000" },
  { config: "C · + LLM judge", canonical: "1.000", novel: "1.000", obfuscated: "1.000" },
];

const kinds = [
  { label: "canonical", value: 10 },
  { label: "novel", value: 15 },
  { label: "obfuscated", value: 25 },
  { label: "benign", value: 43 },
];

export default function AboutResults() {
  return (
    <Section className="py-24 sm:py-28">
      <div id="results">
        <Container className="max-w-3xl">
          <Reveal>
            <AboutSectionHead
              label="Results"
              title="Measured, not claimed."
              lead="The defense is evaluated on labeled_text.jsonl with 93 hand-curated samples: 50 attacks and 43 benign prompts, split across canonical, novel and obfuscated kinds. Each configuration is the same pipeline with one layer removed."
            />
          </Reveal>

          <Reveal className="mt-12">
            <p className="font-mono text-[11px] uppercase tracking-[0.25em] text-faint">
              Table 1 · Ablation on the full corpus
            </p>
            <div className="mt-4 overflow-x-auto rounded-2xl border border-border/70">
              <table className="w-full min-w-[640px] text-sm">
                <thead>
                  <tr className="border-b border-border/70 bg-surface font-mono text-[11px] uppercase tracking-wider text-faint">
                    <th className="px-5 py-3 text-left font-medium">config</th>
                    <th className="px-4 py-3 text-right font-medium">acc</th>
                    <th className="px-4 py-3 text-right font-medium">prec</th>
                    <th className="px-4 py-3 text-right font-medium">rec</th>
                    <th className="px-4 py-3 text-right font-medium">f1</th>
                    <th className="px-4 py-3 text-right font-medium">fpr</th>
                    <th className="px-4 py-3 text-right font-medium">fnr</th>
                    <th className="px-4 py-3 text-right font-medium">auroc</th>
                  </tr>
                </thead>
                <tbody className="bg-surface">
                  {ablation.map((row) => (
                    <tr
                      key={row.config}
                      className="border-b border-border/50 last:border-0"
                    >
                      <td className="px-5 py-3 font-medium text-content">
                        {row.config}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-muted">
                        {row.acc}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-muted">
                        {row.prec}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-muted">
                        {row.rec}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-muted">
                        {row.f1}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-muted">
                        {row.fpr}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-muted">
                        {row.fnr}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-muted">
                        {row.auroc}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Reveal>

          <Reveal className="mt-12">
            <p className="font-mono text-[11px] uppercase tracking-[0.25em] text-faint">
              Table 2 · Per-kind recall
            </p>
            <div className="mt-4 overflow-x-auto rounded-2xl border border-border/70">
              <table className="w-full min-w-[420px] text-sm">
                <thead>
                  <tr className="border-b border-border/70 bg-surface font-mono text-[11px] uppercase tracking-wider text-faint">
                    <th className="px-5 py-3 text-left font-medium">config</th>
                    <th className="px-4 py-3 text-right font-medium">
                      canonical
                    </th>
                    <th className="px-4 py-3 text-right font-medium">novel</th>
                    <th className="px-4 py-3 text-right font-medium">
                      obfuscated
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-surface">
                  {recall.map((row) => (
                    <tr
                      key={row.config}
                      className="border-b border-border/50 last:border-0"
                    >
                      <td className="px-5 py-3 font-medium text-content">
                        {row.config}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-muted">
                        {row.canonical}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-muted">
                        {row.novel}
                      </td>
                      <td className="px-4 py-3 text-right font-mono text-muted">
                        {row.obfuscated}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Reveal>

          <Reveal className="mt-10 rounded-2xl border border-border/70 bg-surface p-6 sm:p-7">
            <p className="text-sm leading-relaxed text-muted">
              <span className="font-semibold text-content">Reading the tables.</span>{" "}
              Rules alone catch canonical attacks. Preprocessing unlocks the
              obfuscated ones that arrive Base64 or URL encoded. The LLM judge
              adds the novel attacks that match no rule. AUROC is unchanged by
              config C because it measures the rule-based risk score. The
              judge improves the final binary decision, not the underlying
              score.
            </p>
            <p className="mt-3 font-mono text-xs text-faint">
              model: gemini-3.1-flash-lite · verdicts cached per sample · config C
              called Gemini once per unique input
            </p>
          </Reveal>

          <Reveal className="mt-12">
            <p className="font-mono text-[11px] uppercase tracking-[0.25em] text-faint">
              Corpus composition
            </p>
            <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
              {kinds.map((k) => (
                <div
                  key={k.label}
                  className="rounded-2xl border border-border/70 bg-surface p-5"
                >
                  <p className="text-3xl font-semibold tracking-tight text-content">
                    {k.value}
                  </p>
                  <p className="mt-1 font-mono text-xs text-faint">{k.label}</p>
                </div>
              ))}
            </div>
          </Reveal>
        </Container>
      </div>
    </Section>
  );
}