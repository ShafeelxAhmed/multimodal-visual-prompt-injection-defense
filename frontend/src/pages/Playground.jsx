import { useEffect, useRef, useState } from "react";

import PageLayout from "../components/layout/PageLayout";
import Container from "../components/common/Container";
import PlaygroundHeader from "../components/playground/PlaygroundHeader";
import ReportPanel from "../components/playground/ReportPanel";
import ChatSection from "../components/playground/ChatSection";

export default function Playground() {
  const [latest, setLatest] = useState({ report: null, insecure: false });
  const [protectionEnabled, setProtectionEnabled] = useState(true);
  const reportRef = useRef(null);

  useEffect(() => {
    const decision = latest.report?.decision?.action;
    if (decision !== "block" && decision !== "review") return;
    requestAnimationFrame(() => {
      reportRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }, [latest]);

  return (
    <PageLayout>
      <Container className="py-12 sm:py-16">
        <PlaygroundHeader
          protectionEnabled={protectionEnabled}
          setProtectionEnabled={setProtectionEnabled}
        />

        <div className="mt-8 space-y-6">
          <ChatSection
            protectionEnabled={protectionEnabled}
            onLatest={setLatest}
          />

          <div ref={reportRef} className="scroll-mt-24">
            <ReportPanel report={latest.report} insecure={latest.insecure} />
          </div>
        </div>
      </Container>
    </PageLayout>
  );
}