import {
  ResponsiveContainer,
  AreaChart,
  Area,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip
} from "recharts";

import { Activity } from "lucide-react";


function TrafficGraph({ data, dataKey, title, color, unit, compact }) {

  return (

    <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">

      <div className="flex items-center gap-2 mb-2">

        <Activity size={20} style={{ color }} />

        <h2 className="text-lg font-bold">
          {title}
        </h2>

      </div>

      <div className="mb-2">

        <span
          className="text-xl font-semibold"
          style={{ color }}
        >
          {data.at(-1)?.[dataKey] ?? 0}
        </span>

        <span className="text-sm text-slate-400 ml-2">
          {unit}
        </span>

      </div>

      <ResponsiveContainer width="100%" height={compact ? 115 : 250}>

        <AreaChart data={data}>

          <defs>

            <linearGradient
              id={`gradient-${dataKey}`}
              x1="0"
              y1="0"
              x2="0"
              y2="1"
            >

              <stop
                offset="5%"
                stopColor={color}
                stopOpacity={0.4}
              />

              <stop
                offset="95%"
                stopColor={color}
                stopOpacity={0}
              />

            </linearGradient>

          </defs>

          <CartesianGrid
            strokeDasharray="3 3"
            stroke="#334155"
          />

          <XAxis
            dataKey="time"
            stroke="#94a3b8"
            tick={{ fontSize: 11 }}
            minTickGap={35}
          />

          <YAxis
            stroke="#94a3b8"
            tick={{ fontSize: 11 }}
            domain={[0, "auto"]}
          />

          <Tooltip
            contentStyle={{
              backgroundColor: "#1e293b",
              border: "1px solid #475569",
              borderRadius: "8px",
              color: "#e2e8f0"
            }}
            formatter={value => [
              `${value} ${unit}`,
              title
            ]}
          />

          <Area
            type="linear"
            dataKey={dataKey}
            stroke={color}
            strokeWidth={2}
            fill={`url(#gradient-${dataKey})`}
            isAnimationActive={false}
          />

        </AreaChart>

      </ResponsiveContainer>

    </div>

  );
}


export default function TrafficChart({ history = [], compact = false }) {

  const chartData = history.map(item => ({

    ...item,

    time: new Date(item.timestamp)
      .toLocaleTimeString()

  }));

  return (

    <div className="space-y-4">

      <div>

        <h2 className="text-lg font-semibold">
          Network Traffic Analysis
        </h2>

        <p className="text-sm text-slate-400">
          Real-time traffic monitoring over the last two minutes
        </p>

      </div>

      <div className={compact ? "grid grid-cols-1 gap-3" : "grid grid-cols-1 lg:grid-cols-2 gap-4"}>

        <TrafficGraph
          data={chartData}
          compact={compact}
          dataKey="packets_per_second"
          title="Packet Rate"
          color="#22d3ee"
          unit="packets/s"
        />

        <TrafficGraph
          data={chartData}
          compact={compact}
          dataKey="bytes_per_second"
          title="Data Transfer Rate"
          color="#a78bfa"
          unit="bytes/s"
        />

      </div>

    </div>

  );
}