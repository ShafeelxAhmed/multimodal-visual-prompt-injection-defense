import { motion } from "framer-motion";
import { FiType, FiImage, FiFile } from "react-icons/fi";

import { INPUT_TYPES } from "../../config/constants";
import { EASE } from "../common/Reveal";

const options = [
  { type: INPUT_TYPES.TEXT, label: "Text", icon: FiType },
  { type: INPUT_TYPES.IMAGE, label: "Image", icon: FiImage },
  { type: INPUT_TYPES.PDF, label: "PDF", icon: FiFile },
];

export default function InputTypeSelector({ inputType, setInputType }) {
  return (
    <div className="inline-flex items-center gap-1 rounded-full border border-border/70 bg-background p-1">
      {options.map(({ type, label, icon: Icon }) => {
        const active = inputType === type;
        return (
          <button
            key={type}
            type="button"
            onClick={() => setInputType(type)}
            aria-pressed={active}
            className={`relative flex items-center gap-2 rounded-full px-4 py-2 font-mono text-xs transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30 ${
              active ? "text-white" : "text-muted hover:text-content"
            }`}
          >
            {active && (
              <motion.span
                layoutId="input-type-pill"
                className="absolute inset-0 rounded-full bg-primary"
                transition={{ duration: 0.4, ease: EASE }}
              />
            )}
            <Icon className="relative z-10 h-3.5 w-3.5" />
            <span className="relative z-10">{label}</span>
          </button>
        );
      })}
    </div>
  );
}