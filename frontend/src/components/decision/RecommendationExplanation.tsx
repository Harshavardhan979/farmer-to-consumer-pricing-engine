import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import type { ExplanationItem } from "@/types/decision"

type RecommendationExplanationProps = {
  items: ExplanationItem[]
  combinedDecision: string
}

export function RecommendationExplanation({
  items,
  combinedDecision,
}: RecommendationExplanationProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Why AgriPrice AI recommends this</CardTitle>
        <CardDescription>Explainable factors from the decision layer</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid gap-3 md:grid-cols-2">
          {items.map((item) => (
            <div key={item.category} className="rounded-lg border px-4 py-3">
              <p className="text-sm font-medium">{item.category}</p>
              <p className="mt-1 text-sm text-muted-foreground">{item.text}</p>
            </div>
          ))}
        </div>
        <div className="rounded-lg border border-primary/20 bg-primary/5 px-4 py-3">
          <p className="text-sm font-medium">Combined decision</p>
          <p className="mt-1">{combinedDecision}</p>
        </div>
      </CardContent>
    </Card>
  )
}
