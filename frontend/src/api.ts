const API_BASE_URL =
  (import.meta as ImportMeta & { env: { VITE_API_BASE_URL?: string } }).env
    .VITE_API_BASE_URL ?? "http://localhost:8001";
export type PredictionFormState = {
  agency: string;
  complaint_type: string;
  borough: string;
  day_of_week: string;
  month: number;
  hour_of_day: number;
};

export type PredictionResponse = {
  predicted_category: string;
  confidence: number;
  model: string;
};

export type ComplaintTypeMetadata = {
  complaint_type: string;
  agencies: string[];
};

type ModelMetrics = {
  generated_at: string;
  model_matches_metrics: boolean | null;
  split: { test_months: string[]; test_records: number };
  overall: {
    accuracy: number;
    complaint_type_lookup_accuracy: number;
    majority_baseline_accuracy: number;
    per_category: Record<
      string,
      { recall: number; precision: number; f1: number; support: number }
    >;
  };
};

type Counts<K extends string> = (Record<K, string | null> & {
  count: number;
})[];
type Responses = {
  "/analytics/categories": Counts<"resolution_category">;
  "/analytics/boroughs": Counts<"borough">;
  "/analytics/agencies": Counts<"agency">;
  "/analytics/top-complaints": Counts<"complaint_type">;
  "/analytics/trends/volume": { month: string; count: number }[];
  "/analytics/trends/resolution": {
    month: string;
    closed_within_7_days_pct: number;
  }[];
  "/metadata/complaint-types": ComplaintTypeMetadata[];
  "/model/metrics": ModelMetrics;
};
export type Endpoint = keyof Responses;
export type Data<P extends Endpoint> = Responses[P];

async function request<T>(path: string, options: RequestInit): Promise<T> {
  const response = await fetch(API_BASE_URL + path, options);
  if (!response.ok) throw new Error(String(response.status));
  return response.json();
}

export function get<P extends Endpoint>(path: P, signal: AbortSignal) {
  return request<Data<P>>(path, { signal });
}

export function predict(form: PredictionFormState, signal: AbortSignal) {
  return request<PredictionResponse>("/predict", {
    method: "POST",
    signal,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      ...form,
      weekend_flag: ["Saturday", "Sunday"].includes(form.day_of_week),
    }),
  });
}
