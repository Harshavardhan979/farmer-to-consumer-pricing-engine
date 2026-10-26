import { CartesianGrid, Line, LineChart, XAxis, YAxis } from "recharts"

import { ChartContainer, ChartTooltip, ChartTooltipContent } from "@/components/ui/chart"
import type { ArrivalsChartPoint } from "@/types/decision"

const chartConfig = {
  arrivals: { label: "Arrivals (tonnes)", color: "var(--chart-3)" },
  predicted: { label: "Predicted", color: "var(--chart-4)" },
}

type MandiArrivalsChartProps = {
  data: ArrivalsChartPoint[]
  loading?: boolean
}

export function MandiArrivalsChart({ data, loading }: MandiArrivalsChartProps) {
  if (loading) {
    return <div className="h-64 rounded-lg bg-muted/40" />
  }

  if (!data.length) {
    return <p className="text-sm text-muted-foreground">No arrivals history available.</p>
  }

  const chartData = data.map((point) => ({
    date: point.date,
    actual: point.predicted ? null : point.arrivals,
    predicted: point.predicted ? point.arrivals : null,
  }))

  return (
    <div className="space-y-2">
      <ChartContainer config={chartConfig} className="h-64 w-full">
        <LineChart data={chartData} margin={{ left: 8, right: 8, top: 8, bottom: 0 }}>
          <CartesianGrid vertical={false} />
          <XAxis dataKey="date" tickLine={false} axisLine={false} minTickGap={24} />
          <YAxis tickLine={false} axisLine={false} width={48} />
          <ChartTooltip content={<ChartTooltipContent />} />
          <Line
            type="monotone"
            dataKey="actual"
            stroke="var(--color-arrivals)"
            strokeWidth={2}
            dot={false}
            connectNulls={false}
          />
          <Line
            type="monotone"
            dataKey="predicted"
            stroke="var(--color-predicted)"
            strokeWidth={2}
            strokeDasharray="6 4"
            dot={{ r: 4 }}
            connectNulls={false}
          />
        </LineChart>
      </ChartContainer>
      <p className="text-xs text-muted-foreground">
        Model 2 predicts next-day mandi arrivals. Lower or higher arrivals are used as a market
        activity signal by the decision layer.
      </p>
    </div>
  )
}
