import { useState } from "react";
import { FiType, FiImage, FiFile, FiSmartphone } from "react-icons/fi";

import Card from "../common/Card";
import Badge from "../common/Badge";
import RiskPill from "../common/RiskPill";
import Loading from "../common/Loading";
import ErrorMessage from "../common/ErrorMessage";

const inputIcon = {
  Text: FiType,
  Image: FiImage,
  PDF: FiFile,
  QR: FiSmartphone,
};

const riskTone = {
  safe: "success",
  low: "success",
  medium: "warning",
  high: "warning",
  critical: "danger",
};

const filters = ["All", "Block", "Review", "Allow"];

export default function ScanHistory({ data = [], loading = true, error = null }) {
  const [filter, setFilter] = useState("All");

  if (error) {
    return (
      <Card className="h-full p-6 sm:p-7">
        <ErrorMessage message="Unable to load scan history." />
      </Card>
    );
  }

  if (loading) {
    return (
      <Card className="h-full p-6 sm:p-7">
        <Loading label="Loading scan history…" />
      </Card>
    );
  }

  const rows =
    filter === "All"
      ? data
      : data.filter((s) => s.decision === filter.toLowerCase());

  return (
    <Card className="h-full p-6 sm:p-7">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-base font-semibold text-content">Scan history</h2>
        <div className="flex flex-wrap gap-1.5">
          {filters.map((f) => (
            <button
              key={f}
              type="button"
              onClick={() => setFilter(f)}
              className={`rounded-full px-3 py-1 font-mono text-xs transition-colors ${
                filter === f
                  ? "bg-primary text-white"
                  : "border border-border/70 bg-background text-muted hover:border-border-strong hover:text-content"
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      <div className="mt-5 max-h-[520px] overflow-y-auto overflow-x-hidden rounded-xl border border-border/40">
        <table className="w-full text-sm">
          <thead className="sticky top-0 z-10 bg-surface-solid">
            <tr className="border-b border-border/70 font-mono text-[11px] uppercase tracking-wider text-faint">
              <th className="w-[52px] px-3 py-3 text-left font-medium">id</th>
              <th className="w-[84px] px-3 py-3 text-left font-medium">input</th>
              <th className="w-[90px] px-3 py-3 text-left font-medium">risk</th>
              <th className="w-[96px] px-3 py-3 text-left font-medium">decision</th>
              <th className="px-3 py-3 text-left font-medium">matched</th>
              <th className="w-[84px] px-3 py-3 text-right font-medium">time</th>
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-3 py-8 text-center font-mono text-xs text-faint">
                  No scans recorded{filter !== "All" ? ` for “${filter}”` : ""} yet.
                </td>
              </tr>
            ) : (
              rows.map((s) => {
                const Icon = inputIcon[s.input] ?? FiType;
                return (
                  <tr
                    key={s.id}
                    className="border-b border-border/50 transition-colors last:border-0 hover:bg-background/60"
                  >
                    <td className="px-3 py-3 font-mono text-xs text-faint">
                      #{s.id}
                    </td>
                    <td className="px-3 py-3">
                      <span className="flex items-center gap-2 text-muted">
                        <Icon className="h-4 w-4 text-faint" />
                        {s.input}
                      </span>
                    </td>
                    <td className="px-3 py-3">
                      <Badge tone={riskTone[s.risk] ?? "neutral"}>{s.risk}</Badge>
                    </td>
                    <td className="px-3 py-3">
                      <RiskPill action={s.decision} />
                    </td>
                    <td className="px-3 py-3 font-mono text-xs text-muted">
                      <span className="block max-w-[180px] truncate sm:max-w-none sm:whitespace-normal sm:break-words" title={s.rules}>
                        {s.rules}
                      </span>
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-xs text-faint whitespace-nowrap">
                      {s.time}
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </Card>
  );
}