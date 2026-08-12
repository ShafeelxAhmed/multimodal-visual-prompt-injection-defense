import api from "./api";

export async function getDashboardSummary({ agent = null } = {}) {
  const response = await api.get("/dashboard/summary", {
    params: agent && agent !== "all" ? { agent } : {},
  });

  return response.data;
}

export async function getScanHistory({
  agent = null,
  decision = null,
  limit = 20,
  offset = 0,
} = {}) {
  const response = await api.get("/dashboard/history", {
    params: {
      ...(agent && agent !== "all" ? { agent } : {}),
      ...(decision ? { decision } : {}),
      limit,
      offset,
    },
  });

  return response.data;
}
