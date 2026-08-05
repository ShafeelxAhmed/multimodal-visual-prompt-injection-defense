import EmptyState from "../common/EmptyState";

export default function SecurityReportPanel({ report }) {
  if (!report) {
    return (
      <div>
        <h2>Security Report</h2>
        <EmptyState message="No scan performed yet." />
      </div>
    );
  }

  return (
    <div>
      <h2>Security Report</h2>

      <p>
        <strong>Risk Score:</strong>{" "}
        {report.risk?.risk_score ?? "N/A"}
      </p>

      <p>
        <strong>Risk Level:</strong>{" "}
        {report.risk?.risk_level ?? "N/A"}
      </p>

      <p>
        <strong>Decision:</strong>{" "}
        {report.decision?.action ?? "N/A"}
      </p>

      <p>
        <strong>Input Type:</strong>{" "}
        {report.metadata?.input_type ?? "N/A"}
      </p>

      <p>
        <strong>OCR Status:</strong>{" "}
        {report.metadata?.extraction?.status ?? "N/A"}
      </p>

      <p>
        <strong>LLM Analysis:</strong>{" "}
        {report.metadata?.llm_analysis?.status ?? "Skipped"}
      </p>

      <h3>Matched Rules</h3>

      {(report.matches ?? []).length > 0 ? (
        <ul>
          {report.matches.map((match, index) => (
            <li key={index}>
              {match.rule_name} ({match.severity})
            </li>
          ))}
        </ul>
      ) : (
        <EmptyState message="No suspicious rules detected." />
      )}
    </div>
  );
}