import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { Row } from "./Charts";
export default function Trend({
  rows,
  percent = false,
}: {
  rows: Row[];
  percent?: boolean;
}) {
  return (
    <ResponsiveContainer width="100%" height={230}>
      <LineChart
        data={rows}
        margin={{ top: 12, right: 14, bottom: 0, left: 0 }}
      >
        <CartesianGrid vertical={false} stroke="#e4eaf2" />
        <XAxis
          dataKey="label"
          interval="preserveStartEnd"
          tickFormatter={(label) => label.slice(0, 3) + " ’" + label.slice(-2)}
          tickMargin={10}
          minTickGap={16}
        />
        <YAxis
          width={48}
          domain={percent ? [0, 100] : [0, "auto"]}
          unit={percent ? "%" : ""}
          allowDecimals={false}
        />
        <Tooltip />
        <Line
          dataKey="value"
          name={percent ? "Closed within 7 days" : "Sampled complaints"}
          unit={percent ? "%" : ""}
          stroke="#2464d3"
          strokeWidth={3}
          dot={{ r: 3 }}
          isAnimationActive={false}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
