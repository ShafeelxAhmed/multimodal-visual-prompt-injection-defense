export async function getDashboardStats() {
  return {
    totalScans: 128,
    safe: 96,
    blocked: 24,
    review: 8,
  };
}

export async function getRecentActivity() {
  return [
    "Blocked prompt injection detected",
    "Safe document scanned",
    "OCR completed successfully",
    "Medium-risk prompt flagged",
  ];
}

export async function getScanHistory() {
  return [
    { id: 1, input: "Text", risk: "High", decision: "Block" },
    { id: 2, input: "PDF", risk: "Safe", decision: "Allow" },
    { id: 3, input: "Image", risk: "Medium", decision: "Review" },
  ];
}