import { lazy, Suspense } from "react";
import { Link } from "react-router";
import { Icon, pages } from "../Layout";
import { Resource } from "../Resource";
import { Breakdown } from "../Charts";

const Trend = lazy(() => import("../Trend"));
const monthLabel = (month: string) =>
  new Date(month + "-01T00:00:00").toLocaleDateString("en-US", {
    month: "short",
    year: "numeric",
  });

export function Overview() {
  return (
    <>
      <h1>Overview</h1>
      <p>
        Explore a periodically refreshed sample of New York City 311 complaints.
      </p>
      <div className="grid">
        <section>
          <h2>Sampled complaints</h2>
          <Resource path="/analytics/trends/volume" name="monthly volume">
            {(data) => {
              const rows = data.map((d) => ({
                label: monthLabel(d.month),
                value: d.count,
              }));
              return (
                <>
                  <strong className="metric">
                    {data
                      .reduce((sum, d) => sum + d.count, 0)
                      .toLocaleString("en-US")}
                  </strong>
                  <Breakdown title="Monthly volume" rows={rows}>
                    <Suspense fallback={<p>Loading chart…</p>}>
                      <Trend rows={rows} />
                    </Suspense>
                  </Breakdown>
                </>
              );
            }}
          </Resource>
        </section>
        <section>
          <h2>Closed within seven days</h2>
          <Resource path="/analytics/categories" name="closure share">
            {(data) => {
              const total = data.reduce((sum, d) => sum + d.count, 0);
              const closed = data
                .filter((d) =>
                  ["Same Day", "1-3 Days", "3-7 Days"].includes(
                    d.resolution_category ?? "",
                  ),
                )
                .reduce((sum, d) => sum + d.count, 0);
              return total ? (
                <strong className="metric">
                  {((100 * closed) / total).toFixed(1)}%
                </strong>
              ) : (
                <p>No sampled complaints.</p>
              );
            }}
          </Resource>
          <Resource
            path="/analytics/trends/resolution"
            name="monthly closure rates"
          >
            {(data) => {
              const rows = data.map((d) => ({
                label: monthLabel(d.month),
                value: Number(d.closed_within_7_days_pct),
              }));
              return (
                <Breakdown title="Monthly share" rows={rows} unit="%">
                  <Suspense fallback={<p>Loading chart…</p>}>
                    <Trend rows={rows} percent />
                  </Suspense>
                </Breakdown>
              );
            }}
          </Resource>
        </section>
      </div>
      <p>
        Months group complaints by creation date. The first and last months may
        be partial.
      </p>
      <div className="links">
        {pages.slice(1).map(([url, title, icon], i) => (
          <Link key={url} to={url}>
            <div className="row">
              <Icon path={icon} />
              <span aria-hidden="true">→</span>
            </div>
            <h2>{title}</h2>
            {
              [
                "Compare boroughs, agencies and outcomes.",
                "Estimate a complaint’s resolution category.",
                "Review accuracy and sampling rules.",
              ][i]
            }
          </Link>
        ))}
      </div>
    </>
  );
}
