import { useState } from "react";

import PageLayout from "../components/layout/PageLayout";
import ProtectionToggle from "../components/playground/ProtectionToggle";
import UploadSection from "../components/playground/UploadSection";
import ChatSection from "../components/playground/ChatSection";
import SecurityReportPanel from "../components/playground/SecurityReportPanel";

export default function Playground() {
  const [report, setReport] = useState(null);

  return (
    <PageLayout>
      <ProtectionToggle />

      <UploadSection setReport={setReport} />

      <ChatSection />

      <SecurityReportPanel report={report} />
    </PageLayout>
  );
}