const API_BASE_URL =
  (import.meta as ImportMeta & { env: { VITE_API_BASE_URL?: string } }).env
    .VITE_API_BASE_URL ?? "/api";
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

export type Role = "Admin" | "Analyst";
export type Member = { id: number; name: string; email: string; role: Role };
export type Session = Member & { expires_at: string };
export type Directory = {
  users: (Member & { active: boolean })[];
  invites: { id: number; email: string; role: Role; expires_at: string }[];
};
export type Delivery = { link: string; expires_at: string };

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

export async function request<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const response = await fetch(API_BASE_URL + path, {
    ...options,
    credentials: "include",
    cache: "no-store",
    headers:
      options.method === "POST"
        ? { "Content-Type": "application/json", "X-NYC311-CSRF": "1" }
        : {},
  });
  if (!response.ok) {
    if (response.status === 401 && !["/auth/login", "/auth/me"].includes(path))
      window.dispatchEvent(new Event("signed-out"));
    if (response.status === 403 && path.startsWith("/admin/"))
      window.dispatchEvent(new Event("check-session"));
    const body = await response.json().catch(() => null);
    throw new ApiError(
      response.status,
      typeof body?.detail === "string"
        ? body.detail
        : "Request failed. Please try again.",
    );
  }
  return response.json();
}

export function post<T = void>(path: string, data: unknown = {}) {
  return request<T>(path, { method: "POST", body: JSON.stringify(data) });
}

export function get<P extends Endpoint>(path: P, signal: AbortSignal) {
  return request<Data<P>>(path, { signal });
}

export function predict(form: PredictionFormState, signal: AbortSignal) {
  return request<PredictionResponse>("/predict", {
    method: "POST",
    signal,
    body: JSON.stringify({
      ...form,
      weekend_flag: ["Saturday", "Sunday"].includes(form.day_of_week),
    }),
  });
}
