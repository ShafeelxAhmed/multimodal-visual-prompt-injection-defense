import { useState } from "react";
import { scanText } from "../../services/scanService";
import InputTypeSelector from "./InputTypeSelector";

export default function UploadSection({ setReport }) {
  const [inputText, setInputText] = useState("");
  const [loading, setLoading] = useState(false);
  const [inputType, setInputType] = useState("text");

  async function handleScan() {
    if (inputType === "text" && !inputText.trim()) {
      alert("Please enter some text to scan.");
      return;
    }

    setLoading(true);

    try {
      if (inputType === "text") {
        const response = await scanText(inputText);
        setReport(response);
        console.log(response);
      } else {
        alert(`${inputType.toUpperCase()} scanning will be connected after the OCR module is completed.`);
      }
    } catch (error) {
      console.error(error);
      alert("Failed to scan. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h2>Scan Input</h2>

      <InputTypeSelector
        inputType={inputType}
        setInputType={setInputType}
      />

      <br />

      {inputType === "text" && (
        <textarea
          rows="6"
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          placeholder="Enter text to scan..."
          disabled={loading}
        />
      )}

      {inputType === "image" && (
        <input
          type="file"
          accept="image/*"
          disabled={loading}
        />
      )}

      {inputType === "pdf" && (
        <input
          type="file"
          accept=".pdf"
          disabled={loading}
        />
      )}

      <br />
      <br />

      <button onClick={handleScan} disabled={loading}>
        {loading ? "Scanning..." : "Scan"}
      </button>
    </div>
  );
}