import { MandiArrivalsChart } from "@/components/decision/MandiArrivalsChart"
import { ModelStateWrapper } from "@/components/decision/ModelStateWrapper"
import { formatPercent, formatTonnes } from "@/lib/format"
import type { DemandPredictionResult } from "@/types/decision"

type DemandPredictionCardProps = {
  demand: DemandPredictionResult
  loading?: boolean
}

export function DemandPredictionCard({ demand, loading }: DemandPredictionCardProps) {
  const status = loading ? "loading" : demand.status

  return (
    <ModelStateWrapper
      title="Market Activity"
      description="Next-day mandi arrival forecast (Model 2)"
      status={status}
      loadingMessage="Estimating market activity..."
      errorMessage={demand.errorMessage}
      emptyMessage="Run a recommendation to see arrival forecasts."
    >
      <div className="space-y-6">
        <div className="grid gap-4 sm:grid-cols-2">
          <Metric label="Today's arrivals" value={formatTonnes(demand.currentArrivalsTonnes)} />
          <Metric
            label="Predicted next-day arrivals"
            value={formatTonnes(demand.predictedArrivalsTonnes)}
          />
          <Metric label="Expected change" value={formatPercent(demand.changePercent)} />
        </div>
        <p className="rounded-lg border bg-muted/30 px-4 py-3 text-sm">{demand.interpretation}</p>
        <div>
          <p className="mb-2 text-sm font-medium">Recent Mandi Arrivals</p>
          <MandiArrivalsChart data={demand.chartData} />
        </div>
      </div>
    </ModelStateWrapper>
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
