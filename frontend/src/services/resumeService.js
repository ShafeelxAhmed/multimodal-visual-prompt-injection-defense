import api from "./api";

const ENDPOINTS = {
  secure: "/resume/analyze",
  insecure: "/resume/analyze/insecure",
};

export async function analyzeResume(file, { mode = "secure" } = {}) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await api.post(
    ENDPOINTS[mode] ?? ENDPOINTS.secure,
    formData,
  );

  return response.data;
}
