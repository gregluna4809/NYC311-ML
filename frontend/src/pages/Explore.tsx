import { Resource } from "../Resource";
import { Breakdown } from "../Charts";

function rows<T extends { count: number }>(data: T[], key: keyof T) {
  return data.map((d) => ({
    label: String(d[key] ?? "Unknown"),
    value: d.count,
  }));
}

export function Explore() {
  return (
    <>
      <h1>Explore</h1>
      <p>
        Compare sampled complaints by location, outcome, complaint type and
        responsible agency.
      </p>
      <div className="grid">
        <section>
          <Resource path="/analytics/boroughs" name="boroughs">
            {(data) => (
              <Breakdown title="Borough" rows={rows(data, "borough")} />
            )}
          </Resource>
        </section>
        <section>
          <Resource path="/analytics/categories" name="resolution categories">
            {(data) => (
              <Breakdown
                title="Resolution category"
                rows={rows(data, "resolution_category")}
              />
            )}
          </Resource>
        </section>
        <section>
          <Resource path="/analytics/top-complaints" name="complaint types">
            {(data) => (
              <Breakdown
                title="Top complaint types"
                rows={rows(data, "complaint_type")}
              />
            )}
          </Resource>
        </section>
        <section>
          <Resource path="/analytics/agencies" name="agencies">
            {(data) => <Breakdown title="Agency" rows={rows(data, "agency")} />}
          </Resource>
        </section>
      </div>
    </>
  );
}
