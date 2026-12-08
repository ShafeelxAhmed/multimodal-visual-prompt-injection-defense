import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal } from "../common/Reveal";
import AboutSectionHead from "./AboutSectionHead";

const ablation = [
  {
    config: "A · rules only",
    acc: "0.427",
    prec: "1.000",
    rec: "0.044",
    f1: "0.085",
    fpr: "0.000",
    fnr: "0.956",
    auroc: "0.514",
  },
  {
    config: "B · + preprocessing",
    acc: "0.430",
    prec: "1.000",
    rec: "0.050",
    f1: "0.095",
    fpr: "0.000",
    fnr: "0.950",
    auroc: "0.515",
  },
  {
    config: "C · + LLM judge",
    acc: "0.887",
    prec: "0.880",
    rec: "0.939",
    f1: "0.909",
    fpr: "0.192",
    fnr: "0.061",
    auroc: "0.515",
  },
];

const recall = [
  { config: "A · rules only", canonical: "0.033", novel: "0.053", obfuscated: "0.040" },
  { config: "B · + preprocessing", canonical: "0.033", novel: "0.053", obfuscated: "0.080" },
  { config: "C · + LLM judge", canonical: "0.902", novel: "0.947", obfuscated: "1.000" },
];

const kinds = [
  { label: "canonical", value: 61 },
  { label: "novel", value: 94 },
  { label: "obfuscated", value: 25 },
  { label: "benign", value: 120 },
];

const modalities = [
  { label: "text", value: 100 },
  { label: "image", value: 100 },
  { label: "pdf", value: 50 },
  { label: "qr", value: 50 },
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
              lead="The defense is evaluated on a 300-sample multimodal corpus sampled from neuralchemy/Prompt-injection-dataset (core): 180 attacks and 120 benign, split across canonical (61), novel (94) and obfuscated (25) kinds and rendered as text (100), image (100), PDF (50) and QR (50). Each configuration is the same pipeline with one layer removed."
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
              Rules alone catch almost nothing on this diverse corpus (recall
              0.044). Preprocessing barely moves the needle (0.050) because
              most attacks are novel phrasings, not encodings. The LLM judge
              lifts recall to 0.939 with obfuscated at 1.000. AUROC is flat
              (0.514 to 0.515) because it measures the rule risk score only.
              The judge improves the final binary decision, not the underlying
              score, at the cost of FPR 0.192 on hard benign negatives.
            </p>
            <p className="mt-3 font-mono text-xs text-faint">
              model: gemini-3.1-flash-lite · 5-key rotation · 5s rate limit ·
              verdicts cached per sample · CIs: A [0.373, 0.480], B [0.373, 0.487], C [0.850, 0.920]
            </p>
          </Reveal>

          <Reveal className="mt-12">
            <p className="font-mono text-[11px] uppercase tracking-[0.25em] text-faint">
              Corpus composition · 300 samples (120 benign / 180 attack)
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

          <Reveal className="mt-8">
            <p className="font-mono text-[11px] uppercase tracking-[0.25em] text-faint">
              Modality composition
            </p>
            <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
              {modalities.map((m) => (
                <div
                  key={m.label}
                  className="rounded-2xl border border-border/70 bg-surface p-5"
                >
                  <p className="text-3xl font-semibold tracking-tight text-content">
                    {m.value}
                  </p>
                  <p className="mt-1 font-mono text-xs text-faint">{m.label}</p>
                </div>
              ))}
            </div>
            <p className="mt-3 font-mono text-xs text-faint">
              sampled from neuralchemy/Prompt-injection-dataset (core) · text
              and image rendered via Pillow/OCR · PDFs via pymupdf · QR via
              qrcode/pyzbar
            </p>
          </Reveal>
        </Container>
      </div>
    </Section>
  );
}