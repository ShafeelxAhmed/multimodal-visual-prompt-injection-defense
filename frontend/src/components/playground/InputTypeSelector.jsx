export default function InputTypeSelector({
  inputType,
  setInputType,
}) {
  return (
    <div>
      <button onClick={() => setInputType("text")}>
        Text
      </button>

      <button onClick={() => setInputType("image")}>
        Image
      </button>

      <button onClick={() => setInputType("pdf")}>
        PDF
      </button>
    </div>
  );
}