import PageLayout from "../components/layout/PageLayout";

import StatisticsCards from "../components/dashboard/StatisticsCards";
import RiskOverview from "../components/dashboard/RiskOverview";
import RecentActivity from "../components/dashboard/RecentActivity";
import ScanHistory from "../components/dashboard/ScanHistory";

export default function Dashboard() {
  return (
    <PageLayout>
      <StatisticsCards />
      <RiskOverview />
      <RecentActivity />
      <ScanHistory />
    </PageLayout>
  );
}