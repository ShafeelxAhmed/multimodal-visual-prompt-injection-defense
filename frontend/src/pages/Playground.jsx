import { useState } from "react";

import PageLayout from "../components/layout/PageLayout";
import PlaygroundLayout from "../components/playground/PlaygroundLayout";
import ProtectionToggle from "../components/playground/ProtectionToggle";
import UploadSection from "../components/playground/UploadSection";
import ChatSection from "../components/playground/ChatSection";
import SecurityReportPanel from "../components/playground/SecurityReportPanel";

export default function Playground() {
  const [report, setReport] = useState(null);
  const [protectionEnabled, setProtectionEnabled] = useState(true);

  return (
    <PageLayout>
      <ProtectionToggle
        enabled={protectionEnabled}
        setEnabled={setProtectionEnabled}
      />

      <PlaygroundLayout
        left={<UploadSection setReport={setReport} />}
        center={
          <ChatSection
          />
        }
        right={<SecurityReportPanel report={report} />}
      />
    </PageLayout>
  );
}