import { ModelStateWrapper } from "@/components/decision/ModelStateWrapper"
import { Badge } from "@/components/ui/badge"
import type { RiskLevel, SpoilageResult } from "@/types/decision"

const RISK_STYLES: Record<RiskLevel, string> = {
  Low: "bg-emerald-100 text-emerald-900 border-emerald-200",
  Medium: "bg-amber-100 text-amber-900 border-amber-200",
  High: "bg-red-100 text-red-900 border-red-200",
}

type SpoilageRiskCardProps = {
  spoilage: SpoilageResult
  loading?: boolean
}

export function SpoilageRiskCard({ spoilage, loading }: SpoilageRiskCardProps) {
  const status = loading ? "loading" : spoilage.status
  const wrapperMessage =
    spoilage.status === "unavailable"
      ? spoilage.errorMessage
      : spoilage.errorMessage

  return (
    <ModelStateWrapper
      title="Spoilage Risk"
      description="Model 4 — needs temperature, humidity, light, and CO₂"
      status={status}
      loadingMessage="Evaluating spoilage risk..."
      errorMessage={wrapperMessage}
      emptyMessage="Run a recommendation to check spoilage model status for your crop and location."
    >
      <div className="space-y-4">
        <div className="flex flex-wrap items-center gap-3">
          <div>
            <p className="text-sm text-muted-foreground">Spoilage risk</p>
            <p className="text-3xl font-semibold tabular-nums">{spoilage.probability}%</p>
          </div>
          <Badge className={RISK_STYLES[spoilage.riskLevel]} variant="outline">
            {spoilage.riskLevel} risk
          </Badge>
        </div>
        <div>
          <p className="mb-2 text-sm font-medium">Expected risk factors</p>
          <ul className="list-disc space-y-1 pl-5 text-sm text-muted-foreground">
            {spoilage.factors.map((factor) => (
              <li key={factor}>{factor}</li>
            ))}
          </ul>
        </div>
      </div>
    </ModelStateWrapper>
  )
}
