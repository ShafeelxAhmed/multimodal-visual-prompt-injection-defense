import { useState } from "react";
import { FiType, FiImage, FiFile, FiSmartphone } from "react-icons/fi";

import Card from "../common/Card";
import Badge from "../common/Badge";
import RiskPill from "../common/RiskPill";
import Loading from "../common/Loading";
import useAsyncData from "../../hooks/useAsyncData";
import { getScanHistory } from "../../services/dashboardService";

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

export default function ScanHistory() {
  const { data, loading } = useAsyncData(getScanHistory);
  const [filter, setFilter] = useState("All");

  if (loading || !data) {
    return (
      <Card className="p-6">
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

      <div className="mt-5 overflow-x-auto">
        <table className="w-full min-w-[640px] text-sm">
          <thead>
            <tr className="border-b border-border/70 font-mono text-[11px] uppercase tracking-wider text-faint">
              <th className="px-3 py-3 text-left font-medium">id</th>
              <th className="px-3 py-3 text-left font-medium">input</th>
              <th className="px-3 py-3 text-left font-medium">risk</th>
              <th className="px-3 py-3 text-left font-medium">decision</th>
              <th className="px-3 py-3 text-left font-medium">matched</th>
              <th className="px-3 py-3 text-right font-medium">time</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((s) => {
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
                    {s.rules}
                  </td>
                  <td className="px-3 py-3 text-right font-mono text-xs text-faint">
                    {s.time}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </Card>
  );
}