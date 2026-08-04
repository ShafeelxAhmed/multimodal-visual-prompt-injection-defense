export default function RecentActivity() {
  const activities = [
    "Blocked prompt injection detected",
    "Safe document scanned",
    "OCR completed successfully",
    "Medium-risk prompt flagged",
  ];

  return (
    <div>
      <h2>Recent Activity</h2>

      <ul>
        {activities.map((activity, index) => (
          <li key={index}>{activity}</li>
        ))}
      </ul>
    </div>
  );
}