import { useState, type ReactNode } from "react";

export type Row = { label: string; value: number };
export function Bars({ rows, unit = "" }: { rows: Row[]; unit?: string }) {
  const max = unit === "%" ? 100 : Math.max(...rows.map((row) => row.value), 1);
  return (
    <div className="bars">
      {rows.map(({ label, value }) => (
        <div key={label}>
          <div className="row">
            <span>{label}</span>
            <b>
              {value.toLocaleString("en-US")}
              {unit}
            </b>
          </div>
          <div className="track">
            <div style={{ width: (value / max) * 100 + "%" }} />
          </div>
        </div>
      ))}
    </div>
  );
}

export function Breakdown({
  title,
  rows,
  unit = "",
  children,
}: {
  title: string;
  rows: Row[];
  unit?: string;
  children?: ReactNode;
}) {
  const [table, setTable] = useState(false);
  return (
    <>
      <div className="row">
        <h2>{title}</h2>
        <div className="switch" role="group" aria-label={title}>
          <button aria-pressed={!table} onClick={() => setTable(false)}>
            Chart
          </button>
          <button aria-pressed={table} onClick={() => setTable(true)}>
            Table
          </button>
        </div>
      </div>
      {table ? (
        <table aria-label={title}>
          <thead>
            <tr>
              <th>{children ? "Month" : title}</th>
              <th>{unit ? "Closed within 7 days" : "Sampled complaints"}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(({ label, value }) => (
              <tr key={label}>
                <td>{label}</td>
                <td>
                  {value.toLocaleString("en-US")}
                  {unit}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        (children ?? <Bars rows={rows} />)
      )}
    </>
  );
}
