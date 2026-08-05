import api from "./api";

export async function scanText(inputText) {
  const response = await api.post("/scan/text", {
    input_text: inputText,
  });

  return response.data;
}

export async function scanFile(file) {
  const formData = new FormData();

  formData.append("file", file);

  const response = await api.post("/scan/file", formData);

  return response.data;
}