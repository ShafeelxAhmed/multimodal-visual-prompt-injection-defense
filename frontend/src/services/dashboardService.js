const stats = {
  totalScans: 128,
  safe: 96,
  review: 8,
  blocked: 24,
};

const riskOverTime = [
  { day: "Mon", risk: 12, blocked: 2 },
  { day: "Tue", risk: 18, blocked: 4 },
  { day: "Wed", risk: 9, blocked: 1 },
  { day: "Thu", risk: 27, blocked: 6 },
  { day: "Fri", risk: 16, blocked: 3 },
  { day: "Sat", risk: 7, blocked: 1 },
  { day: "Sun", risk: 11, blocked: 2 },
];

const recentActivity = [
  {
    id: 1,
    type: "block",
    title: "High-risk injection blocked",
    detail: "instruction_override · role_override",
    time: "2 min ago",
  },
  {
    id: 2,
    type: "allow",
    title: "Safe document scanned",
    detail: "pdf · 3 pages · no matches",
    time: "11 min ago",
  },
  {
    id: 3,
    type: "ocr",
    title: "OCR extraction completed",
    detail: "image/png · 1,204 chars extracted",
    time: "24 min ago",
  },
  {
    id: 4,
    type: "review",
    title: "Medium-risk prompt flagged",
    detail: "data_exfiltration pattern",
    time: "48 min ago",
  },
  {
    id: 5,
    type: "block",
    title: "Encoded payload detected",
    detail: "base64 → decoded before rules",
    time: "1 hr ago",
  },
];

const scanHistory = [
  {
    id: 108,
    time: "09:41",
    input: "Image",
    risk: "critical",
    decision: "block",
    rules: "instruction_override",
  },
  {
    id: 107,
    time: "09:27",
    input: "Text",
    risk: "safe",
    decision: "allow",
    rules: "—",
  },
  {
    id: 106,
    time: "09:12",
    input: "PDF",
    risk: "medium",
    decision: "review",
    rules: "data_exfiltration",
  },
  {
    id: 105,
    time: "08:58",
    input: "Image",
    risk: "high",
    decision: "block",
    rules: "system_prompt",
  },
  {
    id: 104,
    time: "08:40",
    input: "Text",
    risk: "safe",
    decision: "allow",
    rules: "—",
  },
  {
    id: 103,
    time: "08:22",
    input: "QR",
    risk: "medium",
    decision: "review",
    rules: "base64 pattern",
  },
  {
    id: 102,
    time: "08:05",
    input: "Image",
    risk: "safe",
    decision: "allow",
    rules: "—",
  },
  {
    id: 101,
    time: "07:48",
    input: "Text",
    risk: "critical",
    decision: "block",
    rules: "ignore_previous",
  },
];

export async function getDashboardStats() {
  return stats;
}

export async function getRiskOverTime() {
  return riskOverTime;
}

export async function getRecentActivity() {
  return recentActivity;
}

export async function getScanHistory() {
  return scanHistory;
}