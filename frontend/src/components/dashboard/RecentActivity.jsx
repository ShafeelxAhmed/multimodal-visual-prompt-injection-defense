import {
  FiAlertTriangle,
  FiClock,
  FiCheckCircle,
  FiImage,
} from "react-icons/fi";

import Card from "../common/Card";
import Loading from "../common/Loading";
import ErrorMessage from "../common/ErrorMessage";

const typeConfig = {
  block: { icon: FiAlertTriangle, chip: "bg-danger-subtle text-danger" },
  review: { icon: FiClock, chip: "bg-warning-subtle text-warning" },
  allow: { icon: FiCheckCircle, chip: "bg-success-subtle text-success" },
  ocr: { icon: FiImage, chip: "bg-primary-subtle text-primary" },
};

export default function RecentActivity({ data = [], loading = true, error = null }) {
  if (error) {
    return (
      <Card className="h-full p-6 sm:p-7">
        <ErrorMessage message="Unable to load activity feed." />
      </Card>
    );
  }

  if (loading) {
    return (
      <Card className="h-full p-6 sm:p-7">
        <Loading label="Loading activity…" />
      </Card>
    );
  }

  return (
    <Card className="h-full p-6 sm:p-7">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-semibold text-content">Recent activity</h2>
        <span className="font-mono text-[11px] text-faint">live feed</span>
      </div>

      <ol className="mt-6 space-y-6">
        {data.length === 0 ? (
          <p className="font-mono text-xs text-faint">
            No activity recorded yet. Run a scan or chat to populate the feed.
          </p>
        ) : (
          data.map((a) => {
            const cfg = typeConfig[a.type] ?? typeConfig.ocr;
            return (
              <li key={a.id} className="flex gap-4">
                <span
                  className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl ${cfg.chip}`}
                >
                  <cfg.icon className="h-4 w-4" />
                </span>
                <div className="min-w-0 flex-1 border-b border-border/60 pb-6 last:border-0 last:pb-0">
                  <div className="flex items-baseline justify-between gap-3">
                    <p className="text-sm font-semibold text-content">
                      {a.title}
                    </p>
                    <span className="shrink-0 font-mono text-[11px] text-faint">
                      {a.time}
                    </span>
                  </div>
                  <p className="mt-1 font-mono text-xs text-muted">{a.detail}</p>
                </div>
              </li>
            );
          })
        )}
      </ol>
    </Card>
  );
}