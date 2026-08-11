import api from "./api";

const ENDPOINTS = {
  secure: "/chat",
  insecure: "/chat/insecure",
};

export async function sendMessage(
  userQuery,
  { ocrText = "", file = null, confirmed = false, mode = "secure" } = {},
) {
  const formData = new FormData();

  formData.append("user_query", userQuery);

  if (file) {
    formData.append("file", file);
  } else if (ocrText) {
    formData.append("ocr_text", ocrText);
  }

  if (confirmed && mode !== "insecure") {
    formData.append("confirmed", "true");
  }

  const response = await api.post(ENDPOINTS[mode] ?? ENDPOINTS.secure, formData);

  return response.data;
}