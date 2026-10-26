import { Bar, BarChart, CartesianGrid, XAxis, YAxis } from "recharts"

import { ChartContainer, ChartTooltip, ChartTooltipContent } from "@/components/ui/chart"
import { formatInr } from "@/lib/format"
import type { RevenueWaitOption } from "@/types/decision"

const chartConfig = {
  netRevenue: { label: "Estimated net (₹)", color: "var(--chart-2)" },
}

type RevenueForecastChartProps = {
  data: RevenueWaitOption[]
  loading?: boolean
}

export function RevenueForecastChart({ data, loading }: RevenueForecastChartProps) {
  if (loading) {
    return <div className="h-56 rounded-lg bg-muted/40" />
  }

  if (!data.length) {
    return <p className="text-sm text-muted-foreground">No revenue scenario available.</p>
  }

  return (
    <div className="space-y-2">
      <ChartContainer config={chartConfig} className="h-56 w-full">
        <BarChart data={data} margin={{ left: 8, right: 8, top: 8, bottom: 0 }}>
          <CartesianGrid vertical={false} />
          <XAxis dataKey="label" tickLine={false} axisLine={false} />
          <YAxis tickLine={false} axisLine={false} width={64} />
          <ChartTooltip
            content={
              <ChartTooltipContent
                formatter={(value) => formatInr(Number(value))}
              />
            }
          />
          <Bar dataKey="netRevenue" fill="var(--color-netRevenue)" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ChartContainer>
      <p className="text-xs text-muted-foreground">
        Estimated net revenue for alternative selling timings when provided by the optimizer.
      </p>
    </div>
  )
}
