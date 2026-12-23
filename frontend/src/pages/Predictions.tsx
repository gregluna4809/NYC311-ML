import { useEffect, useRef, useState, type FormEvent } from "react";
import {
  predict,
  type ComplaintTypeMetadata,
  type PredictionFormState,
  type PredictionResponse,
} from "../api";
import { Resource } from "../Resource";

const days = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
];
const months = Array.from({ length: 12 }, (_, i) =>
  new Date(2000, i, 1).toLocaleString("en-US", { month: "long" }),
);

function PredictionForm({
  types,
  boroughs,
}: {
  types: ComplaintTypeMetadata[];
  boroughs: string[];
}) {
  const [form, setForm] = useState<PredictionFormState>({
    complaint_type: types[0].complaint_type,
    agency: types[0].agencies[0],
    borough: boroughs[0],
    day_of_week: "Saturday",
    month: 6,
    hour_of_day: 14,
  });
  const [result, setResult] = useState<PredictionResponse>();
  const [status, setStatus] = useState<"idle" | "pending" | "error">("idle");
  const active = useRef<AbortController | null>(null);
  useEffect(() => () => active.current?.abort(), []);
  const output = useRef<HTMLElement>(null);
  useEffect(() => {
    if (result || status === "error") {
      output.current?.scrollIntoView({ block: "nearest" });
    }
  }, [result, status]);

  function change(update: Partial<PredictionFormState>) {
    active.current?.abort();
    setResult(undefined);
    setStatus("idle");
    setForm({ ...form, ...update });
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    active.current?.abort();
    const controller = new AbortController();
    active.current = controller;
    setStatus("pending");
    setResult(undefined);
    try {
      const response = await predict(form, controller.signal);
      if (!controller.signal.aborted) {
        setResult(response);
        setStatus("idle");
      }
    } catch {
      if (!controller.signal.aborted) setStatus("error");
    }
  }

  const selected = types.find((t) => t.complaint_type === form.complaint_type)!;
  const option = (value: string) => <option key={value}>{value}</option>;
  return (
    <div className="grid">
      <section>
        <h2>Complaint details</h2>
        <form onSubmit={submit}>
          <label>
            Complaint type
            <select
              value={form.complaint_type}
              onChange={(e) => {
                const next = types[e.target.selectedIndex];
                change({
                  complaint_type: next.complaint_type,
                  agency: next.agencies[0],
                });
              }}
            >
              {types.map((t) => option(t.complaint_type))}
            </select>
          </label>
          <label>
            Agency
            <select
              value={form.agency}
              onChange={(e) => change({ agency: e.target.value })}
            >
              {selected.agencies.map(option)}
            </select>
          </label>
          <label>
            Borough
            <select
              value={form.borough}
              onChange={(e) => change({ borough: e.target.value })}
            >
              {boroughs.map(option)}
            </select>
          </label>
          <label>
            Day of week
            <select
              value={form.day_of_week}
              onChange={(e) => change({ day_of_week: e.target.value })}
            >
              {days.map(option)}
            </select>
          </label>
          <label>
            Month
            <select
              value={form.month}
              onChange={(e) => change({ month: Number(e.target.value) })}
            >
              {months.map((m, i) => (
                <option key={m} value={i + 1}>
                  {m}
                </option>
              ))}
            </select>
          </label>
          <label>
            Hour (New York time)
            <select
              value={form.hour_of_day}
              onChange={(e) => change({ hour_of_day: Number(e.target.value) })}
            >
              {Array.from({ length: 24 }, (_, i) => (
                <option key={i} value={i}>
                  {String(i).padStart(2, "0")}:00
                </option>
              ))}
            </select>
          </label>
          <button disabled={status === "pending"}>Predict</button>
        </form>
      </section>
      <section ref={output} aria-live="polite">
        <h2>Predicted resolution</h2>
        {status === "pending" && <p>Calculating estimate…</p>}
        {status === "error" && (
          <p role="alert">Prediction unavailable. Please try again.</p>
        )}
        {result ? (
          <>
            <strong className="metric">{result.predicted_category}</strong>
            <p>
              Model probability <b>{(result.confidence * 100).toFixed(1)}%</b>
            </p>
            <p>
              {result.model} estimates the likelihood of this category. Closure
              time is not guaranteed.
            </p>
          </>
        ) : (
          status === "idle" && (
            <p>
              Choose the complaint details and select Predict to see an
              estimate.
            </p>
          )
        )}
      </section>
    </div>
  );
}

export function Predictions() {
  return (
    <>
      <h1>Predictions</h1>
      <p>
        Estimate a resolution category using details known when a complaint is
        filed.
      </p>
      <Resource path="/metadata/complaint-types" name="complaint types">
        {(types) => (
          <Resource path="/analytics/boroughs" name="boroughs">
            {(data) => {
              const boroughs = data.flatMap((d) =>
                d.borough ? [d.borough] : [],
              );
              return boroughs.length ? (
                <PredictionForm types={types} boroughs={boroughs} />
              ) : (
                <p>No boroughs available.</p>
              );
            }}
          </Resource>
        )}
      </Resource>
    </>
  );
}
