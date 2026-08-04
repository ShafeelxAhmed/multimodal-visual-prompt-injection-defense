import api from "./api";

export async function sendMessage(userQuery, ocrText = "") {
  const response = await api.post("/chat", {
    user_query: userQuery,
    ocr_text: ocrText,
  });

  return response.data;
}