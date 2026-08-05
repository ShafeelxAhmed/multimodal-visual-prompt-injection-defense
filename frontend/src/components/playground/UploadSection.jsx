import { useState } from "react";
import { scanText, scanFile } from "../../services/scanService";
import { INPUT_TYPES } from "../../config/constants";
import InputTypeSelector from "./InputTypeSelector";

export default function UploadSection({ setReport }) {
  const [inputText, setInputText] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [inputType, setInputType] = useState(INPUT_TYPES.TEXT);

  async function handleScan() {
    if (inputType === INPUT_TYPES.TEXT && !inputText.trim()) {
      alert("Please enter some text to scan.");
      return;
    }

    if (
      (inputType === INPUT_TYPES.IMAGE ||
        inputType === INPUT_TYPES.PDF) &&
      !selectedFile
    ) {
      alert("Please select a file.");
      return;
    }

    setLoading(true);

    try {
      let response;

      if (inputType === INPUT_TYPES.TEXT) {
        response = await scanText(inputText);
      } else {
        response = await scanFile(selectedFile);
      }

      setReport(response);
      console.log(response);
    } catch (error) {
      console.error(error);
      alert("Failed to scan. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  function handleReset() {
    setInputText("");
    setSelectedFile(null);
    setReport(null);
    setInputType(INPUT_TYPES.TEXT);
  }

  return (
    <div>
      <h2>Scan Input</h2>

      <InputTypeSelector
        inputType={inputType}
        setInputType={setInputType}
      />

      <br />

      {inputType === INPUT_TYPES.TEXT && (
        <textarea
          rows="6"
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          placeholder="Enter text to scan..."
          disabled={loading}
        />
      )}

      {inputType === INPUT_TYPES.IMAGE && (
        <input
          key="image"
          type="file"
          accept="image/*"
          onChange={(e) => setSelectedFile(e.target.files[0])}
          disabled={loading}
        />
      )}

      {inputType === INPUT_TYPES.PDF && (
        <input
          key="pdf"
          type="file"
          accept=".pdf"
          onChange={(e) => setSelectedFile(e.target.files[0])}
          disabled={loading}
        />
      )}

      {selectedFile && <p>Selected: {selectedFile.name}</p>}

      <br />

      <button onClick={handleScan} disabled={loading}>
        {loading ? "Scanning..." : "Scan"}
      </button>

      <button
        onClick={handleReset}
        disabled={loading}
        style={{ marginLeft: "10px" }}
      >
        Reset
      </button>
    </div>
  );
}