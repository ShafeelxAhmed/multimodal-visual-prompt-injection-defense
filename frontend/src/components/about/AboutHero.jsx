import { useState } from "react";
import { motion } from "framer-motion";
import { FiArrowUpRight, FiCheck, FiCopy } from "react-icons/fi";

import Container from "../common/Container";
import Button from "../common/Button";
import { EASE } from "../common/Reveal";

const authors = [
  "Ahmed Shafeel",
  "Ashaya A K",
  "Sameeksha Uday Shetty",
  "Mohammed Aimaan Afzal",
];

const BIBTEX = `@misc{deepsight2026,
  title  = {DeepSight: Multimodal Visual Prompt Injection Defense},
  author = {Shafeel, Ahmed and A K, Ashaya and
            Uday Shetty, Sameeksha and Afzal, Mohammed Aimaan},
  year   = {2026},
  note   = {Backend security middleware for multimodal AI systems}
}`;

export default function AboutHero() {
  const [copied, setCopied] = useState(false);

  async function copyBibtex() {
    try {
      await navigator.clipboard.writeText(BIBTEX);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // clipboard unavailable — ignore
    }
  }

  return (
    <section className="relative overflow-hidden pb-16 pt-24 sm:pt-28">
      <div aria-hidden="true" className="pointer-events-none absolute inset-0">
        <div className="absolute -top-40 right-0 h-[36rem] w-[36rem] rounded-full bg-primary/10 blur-[120px]" />
        <div className="hero-dots absolute inset-0 opacity-60" />
      </div>

      <Container className="relative max-w-3xl">
        <motion.p
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, ease: EASE }}
          className="font-mono text-xs tracking-widest text-faint"
        >
          research / deepsight
        </motion.p>

        <motion.h1
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.06, ease: EASE }}
          className="mt-6 text-4xl font-bold leading-[1.05] tracking-tight text-balance text-content sm:text-6xl"
        >
          Multimodal Visual Prompt Injection Defense
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.14, ease: EASE }}
          className="mt-6 text-sm text-muted"
        >
          {authors.join(" · ")}
        </motion.p>

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.2, ease: EASE }}
          className="mt-8 flex flex-wrap items-center gap-3"
        >
          <Button to="/playground" size="md">
            Try the demo
            <FiArrowUpRight className="h-4 w-4" />
          </Button>
          <Button onClick={copyBibtex} variant="secondary" size="md">
            {copied ? "Copied" : "Cite this work"}
            {copied ? (
              <FiCheck className="h-4 w-4 text-success" />
            ) : (
              <FiCopy className="h-4 w-4" />
            )}
          </Button>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.9, delay: 0.28, ease: EASE }}
          className="mt-12 rounded-2xl border border-border/70 bg-surface p-7 sm:p-8"
        >
          <p className="font-mono text-[11px] uppercase tracking-[0.25em] text-faint">
            Abstract
          </p>
          <p className="mt-4 text-lg italic leading-relaxed text-muted">
            DeepSight is a backend security middleware that inspects the text,
            images, documents and encoded content an AI system receives before
            that content reaches the model. It chains multimodal extraction,
            de-obfuscation, signature-based rule detection, probabilistic risk
            scoring and an LLM security judge into a single explainable
            allow, review, and block decision. On a 300-sample multimodal corpus
            (120 benign, 180 attacks across text, image, PDF and QR) the
            full configuration reaches 0.887 accuracy and 0.939 recall,
            catching canonical, obfuscated and novel injections that no single
            layer catches alone.
          </p>
        </motion.div>
      </Container>
    </section>
  );
}