import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { formatInr, formatPricePerQuintal } from "@/lib/format"
import type { OptimizationRecommendation } from "@/types/decision"

type RecommendationCardProps = {
  recommendation: OptimizationRecommendation
}

export function RecommendationCard({ recommendation }: RecommendationCardProps) {
  return (
    <Card className="border-primary/30 bg-primary/5">
      <CardHeader>
        <CardDescription>Recommended Action</CardDescription>
        <CardTitle className="text-3xl font-medium">Sell within {recommendation.sellingWindow}</CardTitle>
      </CardHeader>
      <CardContent className="grid gap-6 md:grid-cols-2 xl:grid-cols-4">
        <Metric label="Recommended market" value={recommendation.market} />
        <Metric
          label="Target selling price"
          value={formatPricePerQuintal(recommendation.targetPricePerQuintal)}
        />
        <Metric label="Expected revenue" value={formatInr(recommendation.expectedRevenue)} />
        <Metric label="Confidence" value={`${recommendation.confidence}%`} />
        <div className="md:col-span-2 xl:col-span-4">
          <p className="text-sm text-muted-foreground">Primary reason</p>
          <p className="mt-1 text-base">{recommendation.primaryReason}</p>
        </div>
      </CardContent>
    </Card>
  )
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-sm text-muted-foreground">{label}</p>
      <p className="mt-1 text-lg font-medium tabular-nums">{value}</p>
    </div>
  )
}
