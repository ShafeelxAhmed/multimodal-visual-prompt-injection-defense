import { useState } from "react";

import PageLayout from "../components/layout/PageLayout";
import ProtectionToggle from "../components/playground/ProtectionToggle";
import UploadSection from "../components/playground/UploadSection";
import ChatSection from "../components/playground/ChatSection";
import SecurityReportPanel from "../components/playground/SecurityReportPanel";
import InputTypeSelector from "../components/playground/InputTypeSelector";
export default function Playground() {

  const [report, setReport] = useState(null);
  const [inputType, setInputType] = useState("text");
  return (
    <PageLayout>
      <ProtectionToggle />

      <UploadSection setReport={setReport} />
      <InputTypeSelector
    inputType={inputType}
    setInputType={setInputType}
/>
      <ChatSection />

      <SecurityReportPanel report={report} />
    </PageLayout>
  );
}