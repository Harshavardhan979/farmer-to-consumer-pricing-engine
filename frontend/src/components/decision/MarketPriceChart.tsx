import { CartesianGrid, Line, LineChart, XAxis, YAxis } from "recharts"

import { ChartContainer, ChartTooltip, ChartTooltipContent } from "@/components/ui/chart"
import type { PriceChartPoint } from "@/types/decision"

const chartConfig = {
  price: { label: "Price (₹/quintal)", color: "var(--chart-1)" },
  predicted: { label: "Predicted", color: "var(--chart-2)" },
}

type MarketPriceChartProps = {
  data: PriceChartPoint[]
  loading?: boolean
}

export function MarketPriceChart({ data, loading }: MarketPriceChartProps) {
  if (loading) {
    return <div className="h-64 rounded-lg bg-muted/40" />
  }

  if (!data.length) {
    return <p className="text-sm text-muted-foreground">No price history available.</p>
  }

  const chartData = data.map((point) => ({
    date: point.date,
    price: point.price,
    predicted: point.predicted ? point.price : null,
    actual: point.predicted ? null : point.price,
  }))

  return (
    <div className="space-y-2">
      <ChartContainer config={chartConfig} className="h-64 w-full">
        <LineChart data={chartData} margin={{ left: 8, right: 8, top: 8, bottom: 0 }}>
          <CartesianGrid vertical={false} />
          <XAxis dataKey="date" tickLine={false} axisLine={false} minTickGap={24} />
          <YAxis tickLine={false} axisLine={false} width={56} />
          <ChartTooltip content={<ChartTooltipContent />} />
          <Line
            type="monotone"
            dataKey="actual"
            stroke="var(--color-price)"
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
        Historical modal prices with predicted next-day price shown as a dashed extension.
      </p>
    </div>
  )
}
