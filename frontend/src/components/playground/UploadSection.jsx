import { useState } from "react";
import { scanText } from "../../services/scanService";

export default function UploadSection({ setReport }) {
  const [inputText, setInputText] = useState("");
 

  async function handleScan() {
    try {
      const response = await scanText(inputText);
      setReport(response);
      console.log(response);
    } catch (error) {
      console.error(error);
    }
  }

  return (
    <div>
      <h2>Scan Text</h2>

      <textarea
        rows="6"
        value={inputText}
        onChange={(e) => setInputText(e.target.value)}
        placeholder="Enter text to scan..."
      />

      <br />

      <button onClick={handleScan}>
        Scan
      </button>
    </div>
  );
}