import { Bars } from "../Charts";
import { Resource } from "../Resource";

const pct = (v: number) => (100 * v).toFixed(1) + "%";

export function ModelData() {
  return (
    <>
      <h1>Model &amp; Data</h1>
      <p>
        How Enhanced XGBoost performs on later complaints and how the sample is
        prepared.
      </p>
      <Resource path="/model/metrics" name="model measurements">
        {({ overall, split, generated_at, model_matches_metrics }) => {
          const methods = [
            { label: "Enhanced XGBoost", value: overall.accuracy },
            {
              label: "Usual outcome for each complaint type",
              value: overall.complaint_type_lookup_accuracy,
            },
            {
              label: "Most common outcome overall",
              value: overall.majority_baseline_accuracy,
            },
          ];
          const difference =
            (overall.accuracy - overall.complaint_type_lookup_accuracy) * 100;
          return (
            <>
              {model_matches_metrics === false && (
                <p role="alert">
                  The model in use was trained on different data than these
                  measurements.
                </p>
              )}
              <section>
                <h2>Accuracy against baselines</h2>
                <p>
                  Tested on {split.test_records.toLocaleString("en-US")} sampled
                  complaints from {split.test_months.join(" through ")}.
                  Training used earlier records with a seven-day gap before
                  testing.
                </p>
                <Bars
                  rows={methods.map((m) => ({
                    ...m,
                    value: Number((100 * m.value).toFixed(1)),
                  }))}
                  unit="%"
                />
                <p>
                  Model accuracy{" "}
                  {Math.abs(difference) < 0.05
                    ? "matches"
                    : "is " +
                      Math.abs(difference).toFixed(1) +
                      " percentage points " +
                      (difference > 0 ? "above" : "below")}{" "}
                  the complaint type baseline. Evaluated{" "}
                  {new Date(generated_at).toLocaleDateString("en-US", {
                    timeZone: "America/New_York",
                  })}
                  .
                </p>
              </section>
              <section>
                <h2>Results by actual outcome</h2>
                <p>
                  Recall is the share of complaints in each category the model
                  classified correctly.
                </p>
                <div
                  className="scroll"
                  tabIndex={0}
                  role="region"
                  aria-label="Category results"
                >
                  <table>
                    <thead>
                      <tr>
                        <th>Outcome</th>
                        <th>Recall</th>
                        <th>Precision</th>
                        <th>F1</th>
                        <th>Records</th>
                      </tr>
                    </thead>
                    <tbody>
                      {["Same Day", "1-3 Days", "3-7 Days", "Over 7 Days"].map(
                        (label) => {
                          const r = overall.per_category[label];
                          return (
                            r && (
                              <tr key={label}>
                                <th>{label}</th>
                                <td>{pct(r.recall)}</td>
                                <td>{pct(r.precision)}</td>
                                <td>{pct(r.f1)}</td>
                                <td>{r.support.toLocaleString("en-US")}</td>
                              </tr>
                            )
                          );
                        },
                      )}
                    </tbody>
                  </table>
                </div>
              </section>
            </>
          );
        }}
      </Resource>
      <div className="grid">
        <section>
          <h2>How sampling works</h2>
          <p>
            Each refresh samples up to a daily limit from NYC Open Data over 12
            months ending the previous day in New York. Counts describe the
            cleaned sample and cannot measure citywide demand.
          </p>
          <p>
            Each day’s snapshot reflects what was known when that day was
            fetched. We exclude complaints younger than 168 hours at that
            snapshot, even if already closed, to avoid favoring fast closures.
          </p>
        </section>
        <section>
          <h2>How outcomes work</h2>
          <p>
            Closure dates determine outcomes. Same Day means under 24 hours. The
            next cutoffs are 72 and 168 hours. Over 7 Days includes closures at
            or after 168 hours and complaints still open at the snapshot.
          </p>
          <h2>Technology</h2>
          <p>
            Python prepares samples for PostgreSQL. FastAPI serves aggregates
            and XGBoost predictions to a React and TypeScript interface built
            with Vite and Recharts.
          </p>
        </section>
      </div>
    </>
  );
}
