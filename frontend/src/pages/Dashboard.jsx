import { useEffect, useState } from "react";

import PageLayout from "../components/layout/PageLayout";
import DashboardHeader from "../components/dashboard/DashboardHeader";
import StatisticsCards from "../components/dashboard/StatisticsCards";
import RiskOverview from "../components/dashboard/RiskOverview";
import RiskOverTime from "../components/dashboard/RiskOverTime";
import RecentActivity from "../components/dashboard/RecentActivity";
import ScanHistory from "../components/dashboard/ScanHistory";
import {
  getDashboardSummary,
  getScanHistory,
} from "../services/dashboardService";
import {
  toActivity,
  toHistory,
  toRiskTrend,
  toTotals,
} from "../lib/dashboard";

export default function Dashboard() {
  const [agent, setAgent] = useState("all");
  const [result, setResult] = useState({
    agent: null,
    summary: null,
    history: null,
    error: null,
  });

  useEffect(() => {
    let active = true;

    Promise.all([
      getDashboardSummary({ agent }),
      getScanHistory({ agent, limit: 50 }),
    ])
      .then(([summaryData, historyData]) => {
        if (!active) return;
        setResult({
          agent,
          summary: summaryData,
          history: historyData.items ?? [],
          error: null,
        });
      })
      .catch((err) => {
        if (active) {
          setResult({ agent, summary: null, history: null, error: err });
        }
      });

    return () => {
      active = false;
    };
  }, [agent]);

  const loading = result.agent !== agent;
  const error = result.error;
  const summary = result.summary;
  const history = result.history ?? [];

  return (
    <PageLayout>
      <div className="mx-auto w-full max-w-7xl px-6 py-16 sm:py-20">
        <div className="grid grid-cols-12 gap-6">
          <DashboardHeader agent={agent} setAgent={setAgent} />

          <StatisticsCards
            totals={summary ? toTotals(summary) : null}
            loading={loading}
            error={error}
          />

          <div className="col-span-12 md:col-span-5 lg:col-span-4">
            <RiskOverview
              totals={summary ? toTotals(summary) : null}
              loading={loading}
              error={error}
            />
          </div>

          <div className="col-span-12 md:col-span-7 lg:col-span-8">
            <RiskOverTime
              data={summary ? toRiskTrend(summary.activity_over_time) : []}
              loading={loading}
              error={error}
            />
          </div>

          <div className="col-span-12 md:col-span-5 lg:col-span-5">
            <RecentActivity
              data={summary ? toActivity(summary.recent) : []}
              loading={loading}
              error={error}
            />
          </div>

          <div className="col-span-12 md:col-span-7 lg:col-span-7">
            <ScanHistory
              data={toHistory(history)}
              loading={loading}
              error={error}
            />
          </div>
        </div>
      </div>
    </PageLayout>
  );
}
