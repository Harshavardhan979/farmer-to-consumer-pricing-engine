import { RevenueForecastChart } from "@/components/decision/RevenueForecastChart"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { formatInr, formatPricePerQuintal, formatQuantity } from "@/lib/format"
import type { RevenueScenario } from "@/types/decision"

type RevenueScenarioProps = {
  revenue: RevenueScenario
}

export function RevenueScenarioCard({ revenue }: RevenueScenarioProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Expected Revenue</CardTitle>
        <CardDescription>Estimated outcomes from your latest recommendation</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Metric label="Quantity" value={formatQuantity(revenue.quantityKg)} />
          <Metric
            label="Recommended price"
            value={formatPricePerQuintal(revenue.recommendedPricePerQuintal)}
          />
          <Metric label="Expected gross revenue" value={formatInr(revenue.grossRevenue)} />
          <Metric label="Estimated transport" value={formatInr(revenue.transportCost)} />
          <Metric label="Estimated net" value={formatInr(revenue.netRevenue)} />
        </div>
        <RevenueForecastChart data={revenue.waitOptions} />
      </CardContent>
    </Card>
  )
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border px-4 py-3">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="mt-1 text-sm font-medium tabular-nums">{value}</p>
    </div>
  )
}
