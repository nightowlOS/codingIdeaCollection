"use client";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

interface SentimentData {
  ts: number;
  score: number;
}

interface SentimentChartProps {
  data: SentimentData[];
}

export function SentimentChart({ data }: SentimentChartProps) {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart
        data={data}
        margin={{
          top: 5,
          right: 30,
          left: 20,
          bottom: 5,
        }}
      >
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis
          dataKey="ts"
          type="number"
          domain={['dataMin', 'dataMax']}
          tickFormatter={(unixTime) => new Date(unixTime * 1000).toLocaleTimeString()}
          label={{ value: "Time", position: "insideBottom", offset: -5 }}
        />
        <YAxis domain={[-1, 1]} label={{ value: 'Sentiment Score', angle: -90, position: 'insideLeft' }} />
        <Tooltip
            labelFormatter={(unixTime) => new Date(unixTime * 1000).toLocaleString()}
            formatter={(value) => [value, "Score"]}
        />
        <Legend />
        <Line
          type="monotone"
          dataKey="score"
          stroke="#8884d8"
          activeDot={{ r: 8 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
