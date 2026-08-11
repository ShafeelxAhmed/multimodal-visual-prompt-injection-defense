import { useState } from "react";
import { FiCheck, FiCopy } from "react-icons/fi";

import Container from "../common/Container";
import Section from "../common/Section";
import { Reveal } from "../common/Reveal";
import AboutSectionHead from "./AboutSectionHead";

const references = [
  {
    label: "Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., & Fritz, M. (2023).",
    title:
      "Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection. arXiv:2302.12173.",
  },
  {
    label: "Kang, D., Li, X., Stoica, I., Guestrin, C., Zaharia, M., & Hashimoto, T. (2023).",
    title:
      "Exploiting Programmatic Behavior of LLMs: Dual-Use Through Standard Security Attacks. arXiv:2302.05733.",
  },
  {
    label: "OWASP Foundation. (2025).",
    title:
      "OWASP Top 10 for Large Language Model Applications — LLM01: Prompt Injection.",
  },
  {
    label: "DeepSight Project. (2026).",
    title:
      "Project documentation — architecture, API reference and labeled evaluation corpus (labeled_text.jsonl).",
  },
];

const BIBTEX = `@misc{deepsight2026,
  title  = {DeepSight: Multimodal Visual Prompt Injection Defense},
  author = {Shafeel, Ahmed and A K, Ashaya and
            Uday Shetty, Sameeksha and Afzal, Mohammed Aimaan},
  year   = {2026},
  note   = {Backend security middleware for multimodal AI systems}
}`;

function BibtexBox() {
  const [copied, setCopied] = useState(false);

  async function copy() {
    try {
      await navigator.clipboard.writeText(BIBTEX);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // clipboard unavailable — ignore
    }
  }

  return (
    <div className="relative mt-12 overflow-hidden rounded-2xl bg-[#1b2133]">
      <div className="flex items-center justify-between border-b border-[#2a3147] px-5 py-3">
        <p className="font-mono text-xs text-[#aab2c5]">cite.bib</p>
        <button
          onClick={copy}
          type="button"
          className="inline-flex items-center gap-1.5 rounded-full border border-[#3a4358] px-3 py-1 font-mono text-xs text-[#e6e9f2] transition-colors hover:bg-white/10"
        >
          {copied ? (
            <>
              <FiCheck className="h-3.5 w-3.5" />
              copied
            </>
          ) : (
            <>
              <FiCopy className="h-3.5 w-3.5" />
              copy
            </>
          )}
        </button>
      </div>
      <pre className="overflow-x-auto p-5 font-mono text-xs leading-relaxed text-[#cdd3e1]">
        {BIBTEX}
      </pre>
    </div>
  );
}

export default function AboutReferences() {
  return (
    <Section className="py-24 sm:py-28">
      <div id="references">
        <Container className="max-w-3xl">
          <Reveal>
            <AboutSectionHead
              label="References"
              title="Foundations and prior work."
            />
          </Reveal>

          <Reveal className="mt-10">
            <ol className="space-y-4">
              {references.map((r, i) => (
                <li
                  key={r.title}
                  className="grid gap-3 border-b border-border/60 pb-4 last:border-0 last:pb-0 md:grid-cols-[3rem_1fr]"
                >
                  <span className="font-mono text-sm font-semibold text-primary/40">
                    [{i + 1}]
                  </span>
                  <div>
                    <p className="text-sm font-semibold text-content">
                      {r.label}
                    </p>
                    <p className="mt-1 text-sm leading-relaxed text-muted">
                      {r.title}
                    </p>
                  </div>
                </li>
              ))}
            </ol>
          </Reveal>

          <Reveal>
            <BibtexBox />
          </Reveal>
        </Container>
      </div>
    </Section>
  );
}