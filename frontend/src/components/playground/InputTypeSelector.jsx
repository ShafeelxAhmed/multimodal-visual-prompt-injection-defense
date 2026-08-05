import { INPUT_TYPES } from "../../config/constants";

export default function InputTypeSelector({
  inputType,
  setInputType,
}) {
  return (
    <div>
      <button
        onClick={() => setInputType(INPUT_TYPES.TEXT)}
        disabled={inputType === INPUT_TYPES.TEXT}
      >
        Text
      </button>

      <button
        onClick={() => setInputType(INPUT_TYPES.IMAGE)}
        disabled={inputType === INPUT_TYPES.IMAGE}
      >
        Image
      </button>

      <button
        onClick={() => setInputType(INPUT_TYPES.PDF)}
        disabled={inputType === INPUT_TYPES.PDF}
      >
        PDF
      </button>
    </div>
  );
}