export default function ProtectionToggle({
  enabled,
  setEnabled,
}) {
  return (
    <div>
      <h2>Protection</h2>

      <label>
        <input
          type="checkbox"
          checked={enabled}
          onChange={() => setEnabled(!enabled)}
        />

        {enabled ? "Protected Mode" : "Vulnerable Mode"}
      </label>
    </div>
  );
}