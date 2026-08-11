import { FiShield } from "react-icons/fi";

export default function ProtectionToggle({ enabled, setEnabled }) {
  return (
    <div className="flex items-center gap-3">
      <div className="hidden text-right sm:block">
        <p className="text-sm font-semibold text-content">Protected Mode</p>
        <p className="text-xs text-muted">
          {enabled ? "Full security pipeline" : "Direct to model — no gate"}
        </p>
      </div>

      <button
        type="button"
        role="switch"
        aria-checked={enabled}
        aria-label="Toggle protected mode"
        onClick={() => setEnabled(!enabled)}
        className={`relative inline-flex h-8 w-14 shrink-0 items-center rounded-full transition-colors duration-300 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30 focus-visible:ring-offset-2 ${
          enabled ? "bg-primary" : "bg-border-strong"
        }`}
      >
        <span
          aria-hidden="true"
          className={`flex h-6 w-6 items-center justify-center rounded-full bg-white shadow-sm transition-transform duration-300 ${
            enabled ? "translate-x-7" : "translate-x-1"
          }`}
        >
          <FiShield
            className={`h-3.5 w-3.5 transition-colors ${
              enabled ? "text-primary" : "text-danger"
            }`}
          />
        </span>
      </button>
      <span
        className={`font-mono text-xs font-semibold ${
          enabled ? "text-success" : "text-danger"
        }`}
      >
        {enabled ? "ON" : "OFF"}
      </span>
    </div>
  );
}