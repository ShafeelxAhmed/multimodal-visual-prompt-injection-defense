export default function ScanHistory() {
  const scans = [
    {
      id: 1,
      input: "Text",
      risk: "High",
      decision: "Block",
    },
    {
      id: 2,
      input: "PDF",
      risk: "Safe",
      decision: "Allow",
    },
    {
      id: 3,
      input: "Image",
      risk: "Medium",
      decision: "Review",
    },
  ];

  return (
    <div>
      <h2>Scan History</h2>

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Input</th>
            <th>Risk</th>
            <th>Decision</th>
          </tr>
        </thead>

        <tbody>
          {scans.map((scan) => (
            <tr key={scan.id}>
              <td>{scan.id}</td>
              <td>{scan.input}</td>
              <td>{scan.risk}</td>
              <td>{scan.decision}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}