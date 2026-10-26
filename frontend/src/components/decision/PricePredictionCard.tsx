import { ModelStateWrapper } from "@/components/decision/ModelStateWrapper"
import { MarketPriceChart } from "@/components/decision/MarketPriceChart"
import { formatPercent, formatPricePerQuintal } from "@/lib/format"
import type { PricePredictionResult } from "@/types/decision"

type PricePredictionCardProps = {
  price: PricePredictionResult
  loading?: boolean
}

export function PricePredictionCard({ price, loading }: PricePredictionCardProps) {
  const status = loading ? "loading" : price.status

  return (
    <ModelStateWrapper
      title="Price Prediction"
      description="Next-day modal price forecast (Model 1)"
      status={status}
      loadingMessage="Predicting market price..."
      errorMessage={price.errorMessage}
      emptyMessage="Run a recommendation to see the price forecast."
    >
      <div className="space-y-6">
        <div className="grid gap-4 sm:grid-cols-2">
          <Metric label="Current modal price" value={formatPricePerQuintal(price.currentPricePerQuintal)} />
          <Metric label="Predicted next-day price" value={formatPricePerQuintal(price.predictedPricePerQuintal)} />
          <Metric
            label="Expected range"
            value={`${formatPricePerQuintal(price.priceRangeMin)} – ${formatPricePerQuintal(price.priceRangeMax)}`}
          />
          <Metric label="Change" value={formatPercent(price.changePercent)} />
          <Metric label="Confidence" value={`${price.confidence}%`} />
          <Metric label="Trend" value={price.trend} />
        </div>
        <div>
          <p className="mb-2 text-sm font-medium">Market Price Trend</p>
          <MarketPriceChart data={price.chartData} />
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
