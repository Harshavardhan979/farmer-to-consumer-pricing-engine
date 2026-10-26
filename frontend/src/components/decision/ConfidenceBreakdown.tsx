import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import type { ConfidenceBreakdown } from "@/types/decision"

type ConfidenceBreakdownProps = {
  confidence: ConfidenceBreakdown
}

export function ConfidenceBreakdownCard({ confidence }: ConfidenceBreakdownProps) {
  const items = [
    { label: "Price prediction", value: confidence.price },
    { label: "Market activity", value: confidence.marketActivity },
    { label: "Freshness", value: confidence.freshness },
    { label: "Spoilage", value: confidence.spoilage },
  ]

  return (
    <Card>
      <CardHeader>
        <CardTitle>Confidence</CardTitle>
        <CardDescription>
          {confidence.isIllustrative
            ? "Illustrative confidence for demo mode until model calibration is connected."
            : "Model confidence breakdown"}
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="rounded-lg border bg-muted/30 px-4 py-3">
          <p className="text-sm text-muted-foreground">Overall recommendation confidence</p>
          <p className="text-3xl font-semibold tabular-nums">{confidence.overall}%</p>
        </div>
        <div className="grid gap-3 sm:grid-cols-2">
          {items.map((item) => (
            <div key={item.label} className="space-y-2">
              <div className="flex items-center justify-between text-sm">
                <span>{item.label}</span>
                <span className="tabular-nums font-medium">{item.value}%</span>
              </div>
              <div className="h-2 rounded-full bg-muted">
                <div
                  className="h-2 rounded-full bg-primary transition-all"
                  style={{ width: `${item.value}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
