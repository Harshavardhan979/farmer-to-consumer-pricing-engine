import { Link } from "react-router-dom"

import {
  RecommendationCard,
  FarmerInputPanel,
  PredictionPipeline,
} from "@/components/decision"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { useDecisionAnalysis } from "@/hooks/useDecisionAnalysis"
import { formatInr, formatPricePerQuintal } from "@/lib/format"

export function AnalyzePage() {
  const {
    input,
    result,
    pipelineStages,
    pipelineMessage,
    isAnalyzing,
    error,
    runAnalysis,
    updateInput,
  } = useDecisionAnalysis()

  async function handleAnalyze() {
    await runAnalysis(input)
  }

  const hasResult = pipelineStages.some((stage) => stage.status === "complete")

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div>
        <h2 className="font-heading text-2xl font-medium">Analyze & Recommend</h2>
        <p className="mt-1 text-muted-foreground">
          Run the full AgriPrice AI inference pipeline for your crop and selling decision.
        </p>
      </div>

      <FarmerInputPanel
        input={input}
        onChange={updateInput}
        onSubmit={handleAnalyze}
        isAnalyzing={isAnalyzing}
      />

      <PredictionPipeline
        stages={pipelineStages}
        message={pipelineMessage}
        visible={isAnalyzing || hasResult}
      />

      {error ? (
        <div className="rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3 text-sm text-destructive">
          {error}
        </div>
      ) : null}

      {hasResult && !isAnalyzing ? (
        <div className="space-y-4">
          <RecommendationCard recommendation={result.recommendation} />
          <Card>
            <CardHeader>
              <CardTitle>Quick summary</CardTitle>
              <CardDescription>Condensed output from the latest analysis run</CardDescription>
            </CardHeader>
            <CardContent className="grid gap-3 sm:grid-cols-2">
              <SummaryItem
                label="Predicted price"
                value={formatPricePerQuintal(result.price.predictedPricePerQuintal)}
              />
              <SummaryItem
                label="Predicted arrivals"
                value={`${result.demand.predictedArrivalsTonnes} tonnes`}
              />
              <SummaryItem label="Freshness" value={`${result.freshness.score}/100`} />
              <SummaryItem
                label="Estimated net"
                value={formatInr(result.revenue.netRevenue)}
              />
            </CardContent>
          </Card>
          <Button render={<Link to="/dashboard" />}>View full dashboard</Button>
        </div>
      ) : null}
    </div>
  )
}

function SummaryItem({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border px-4 py-3">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="mt-1 text-sm font-medium tabular-nums">{value}</p>
    </div>
  )
}
