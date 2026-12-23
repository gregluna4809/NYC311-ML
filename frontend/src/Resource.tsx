import { useState, useEffect, type ReactNode } from "react";
import { get, type Endpoint, type Data } from "./api";

export function Resource<P extends Endpoint>({
  path,
  name,
  children,
}: {
  path: P;
  name: string;
  children: (data: Data<P>) => ReactNode;
}) {
  const [attempt, retry] = useState(0);
  const [data, setData] = useState<Data<P> | null>();
  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    get(path, signal).then(
      (value) => {
        if (!signal.aborted) setData(value);
      },
      () => {
        if (!signal.aborted) setData(null);
      },
    );
    return () => controller.abort();
  }, [path, attempt]);

  if (data === undefined) return <p role="status">Loading {name}…</p>;
  if (data === null)
    return (
      <div role="alert">
        Couldn’t load {name}.{" "}
        <button
          onClick={() => {
            setData(undefined);
            retry(attempt + 1);
          }}
        >
          Retry
        </button>
      </div>
    );
  if (Array.isArray(data) && !data.length) return <p>No {name} available.</p>;
  return children(data);
}
