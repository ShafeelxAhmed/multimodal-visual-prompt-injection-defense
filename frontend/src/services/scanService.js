import api from "./api";

export async function scanText(inputText) {
  const response = await api.post("/scan/text", {
    input_text: inputText,
  });

  return response.data;
}