import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { ChartSeries } from "../../types/chat";

const COLORS = ["#17A39B", "#7A1C24", "#F2994A", "#2563EB", "#8B5CF6"];

export function AnalyticsChart({ chart }: { chart: ChartSeries }) {
  if (!chart.data.length) return null;

  return (
    <div className="my-3 rounded-xl border border-[#E5DDD0] bg-white p-4 shadow-xs">
      <h4 className="mb-3 text-xs font-semibold text-[#7A1C24]">
        {chart.title}
      </h4>
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          {chart.type === "line" ? (
            <LineChart data={chart.data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#EFE9DF" />
              <XAxis dataKey={chart.x_key} stroke="#64748b" fontSize={11} />
              <YAxis stroke="#64748b" fontSize={11} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#ffffff",
                  borderColor: "#E5DDD0",
                  color: "#0f172a",
                  fontSize: "12px",
                }}
              />
              <Legend />
              {chart.y_keys.map((key, idx) => (
                <Line
                  key={key}
                  type="monotone"
                  dataKey={key}
                  stroke={COLORS[idx % COLORS.length]}
                  strokeWidth={2}
                  dot={false}
                />
              ))}
            </LineChart>
          ) : chart.type === "bar" ? (
            <BarChart data={chart.data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#EFE9DF" />
              <XAxis dataKey={chart.x_key} stroke="#64748b" fontSize={11} />
              <YAxis stroke="#64748b" fontSize={11} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#ffffff",
                  borderColor: "#E5DDD0",
                  color: "#0f172a",
                  fontSize: "12px",
                }}
              />
              <Legend />
              {chart.y_keys.map((key, idx) => (
                <Bar
                  key={key}
                  dataKey={key}
                  fill={COLORS[idx % COLORS.length]}
                  radius={[4, 4, 0, 0]}
                />
              ))}
            </BarChart>
          ) : (
            <PieChart>
              <Pie
                data={chart.data}
                dataKey={chart.y_keys[0]}
                nameKey={chart.x_key}
                cx="50%"
                cy="50%"
                outerRadius={80}
                label
              >
                {chart.data.map((_, idx) => (
                  <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  backgroundColor: "#ffffff",
                  borderColor: "#E5DDD0",
                  color: "#0f172a",
                  fontSize: "12px",
                }}
              />
              <Legend />
            </PieChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  );
}
