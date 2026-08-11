import PageLayout from "../components/layout/PageLayout";

import DashboardHeader from "../components/dashboard/DashboardHeader";
import StatisticsCards from "../components/dashboard/StatisticsCards";
import RiskOverview from "../components/dashboard/RiskOverview";
import RiskOverTime from "../components/dashboard/RiskOverTime";
import RecentActivity from "../components/dashboard/RecentActivity";
import ScanHistory from "../components/dashboard/ScanHistory";

export default function Dashboard() {
  return (
    <PageLayout>
      <div className="mx-auto w-full max-w-7xl px-6 py-16 sm:py-20">
        <div className="grid grid-cols-12 gap-6">
          <DashboardHeader />

          <StatisticsCards />

          <div className="col-span-12 md:col-span-5 lg:col-span-4">
            <RiskOverview />
          </div>

          <div className="col-span-12 md:col-span-7 lg:col-span-8">
            <RiskOverTime />
          </div>

          <div className="col-span-12 md:col-span-5 lg:col-span-5">
            <RecentActivity />
          </div>

          <div className="col-span-12 md:col-span-7 lg:col-span-7">
            <ScanHistory />
          </div>
        </div>
      </div>
    </PageLayout>
  );
}