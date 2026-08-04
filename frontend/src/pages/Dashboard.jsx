import PageLayout from "../components/layout/PageLayout";

import Stats from "../components/dashboard/StatisticsCards";
import RiskOverview from "../components/dashboard/RiskOverview";
import RecentActivity from "../components/dashboard/RecentActivity";
import History from "../components/dashboard/ScanHistory";
import ScanHistory from "../components/dashboard/ScanHistory";
export default function Dashboard() {
  return (
    <PageLayout>
      <Stats />
      <RiskOverview />
      <RecentActivity />
      <SacnHistory />
    </PageLayout>
  );
}