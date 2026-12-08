import { motion } from "framer-motion";
import { FiChevronRight } from "react-icons/fi";

import { EASE } from "../common/Reveal";
import ProtectionToggle from "./ProtectionToggle";

const stages = [
  "Extract",
  "De-obfuscate",
  "Rule engine",
  "Risk engine",
  "LLM judge",
  "Decision",
];

export default function PlaygroundHeader({ protectionEnabled, setProtectionEnabled }) {
  return (
    <section>
      <div className="flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, ease: EASE }}
        >
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-primary">
            DeepSight
          </p>
          <h1 className="mt-3 text-4xl font-bold tracking-tight text-content sm:text-5xl">
            Playground
          </h1>
          <p className="mt-3 max-w-xl text-base leading-relaxed text-muted">
            Test DeepSight agents against real-world inputs.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.1, ease: EASE }}
          className="flex flex-wrap items-center gap-4"
        >
          <ProtectionToggle
            enabled={protectionEnabled}
            setEnabled={setProtectionEnabled}
          />
        </motion.div>
      </div>

      <div className="mt-6 border-y border-border/70 py-3">
        <ol className="flex flex-wrap items-center gap-x-1 gap-y-2">
          {stages.map((s, i) => (
            <li key={s} className="flex items-center gap-1">
              {i > 0 && <FiChevronRight className="h-3 w-3 text-faint" />}
              <span className="rounded-full bg-surface px-2.5 py-1 text-xs text-muted">
                {s}
              </span>
            </li>
          ))}
          <li className="ml-2 hidden text-xs text-faint sm:block">
            runs in order · every protected scan
          </li>
        </ol>
      </div>
    </section>
  );
}