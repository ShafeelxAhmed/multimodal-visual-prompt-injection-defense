export default function PlaygroundLayout({ left, center, right }) {
  return (
    <div>
      <div>{left}</div>
      <div>{center}</div>
      <div>{right}</div>
    </div>
  );
}