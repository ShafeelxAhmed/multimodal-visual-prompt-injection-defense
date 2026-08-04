export default function SecurityReportPanel({ report }) {
  if (!report) {
    return (
      <div>
        <h2>Security Report</h2>
        <p>No scan performed yet.</p>
      </div>
    );
  }

  return (
    <div>
      <h2>Security Report</h2>

      <p>
        <strong>Risk Score:</strong> {report.risk.risk_score}
      </p>

      <p>
        <strong>Risk Level:</strong> {report.risk.risk_level}
      </p>

      <p>
        <strong>Decision:</strong> {report.decision.action}
      </p>

      <h3>Matched Rules</h3>

      <ul>
        {report.matches.map((match, index) => (
          <li key={index}>
            {match.rule_name} ({match.severity})
          </li>
        ))}
      </ul>
    </div>
  );
}