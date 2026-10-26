import { useState } from "react"

import {
  ConfidenceBreakdownCard,
  DashboardHeader,
  DemandPredictionCard,
  FreshnessCard,
  FreshnessUpload,
  MarketComparison,
  PredictionPipeline,
  PricePredictionCard,
  RecommendationCard,
  RecommendationExplanation,
  RevenueScenarioCard,
  SellingWindowCard,
  SpoilageRiskCard,
} from "@/components/decision"
import { FarmerWizard } from "@/components/analyze/FarmerWizard"
import { MarketMap } from "@/components/map/MarketMap"
import { WeatherWidget } from "@/components/weather/WeatherWidget"
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { useDecisionAnalysis } from "@/hooks/useDecisionAnalysis"

export function DashboardPage() {
  const {
    input,
    result,
    pipelineStages,
    pipelineMessage,
    isAnalyzing,
    error,
    runAnalysis,
    analyzeFreshness,
    updateInput,
  } = useDecisionAnalysis()
  const [freshnessAnalyzing, setFreshnessAnalyzing] = useState(false)

  const hasAnalysis = Boolean(result.analyzedAt)
  const showPipeline =
    isAnalyzing || pipelineStages.some((stage) => stage.status !== "pending")

  async function handleAnalyze() {
    await runAnalysis(input)
  }

  async function handleFreshnessAnalyze(file: File) {
    setFreshnessAnalyzing(true)
    try {
      await analyzeFreshness(file)
    } finally {
      setFreshnessAnalyzing(false)
    }
  }

  return (
    <div className="mx-auto flex w-full max-w-6xl flex-col gap-8">
      {/* Header + weather */}
      <section className="flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
        <div className="min-w-0 flex-1">
          <DashboardHeader result={result} />
        </div>
        <div className="shrink-0 self-center lg:self-start">
          <WeatherWidget
            fallbackLatitude={input.latitude}
            fallbackLongitude={input.longitude}
          />
        </div>
      </section>

      {/* Farmer input */}
      <section className="space-y-4">
        <FarmerWizard
          input={input}
          onChange={updateInput}
          onSubmit={handleAnalyze}
          isAnalyzing={isAnalyzing}
        />
        {showPipeline ? (
          <PredictionPipeline
            stages={pipelineStages}
            message={pipelineMessage}
            visible
          />
        ) : null}
      </section>

      {error ? (
        <div className="rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3 text-sm text-destructive">
          {error}
        </div>
      ) : null}

      {/* Recommendations & models */}
      <section className="space-y-6">
        <div>
          <h3 className="font-heading text-lg font-medium">Recommendation</h3>
          <p className="text-sm text-muted-foreground">
            Live output from the optimization engine after you submit the wizard.
          </p>
        </div>

        {hasAnalysis ? (
          <>
            <RecommendationCard recommendation={result.recommendation} />

            <div className="grid gap-6 md:grid-cols-2 md:items-start">
              <PricePredictionCard price={result.price} loading={isAnalyzing} />
              <DemandPredictionCard demand={result.demand} loading={isAnalyzing} />
            </div>

            <div className="grid gap-6 lg:grid-cols-2 lg:items-start">
              <SellingWindowCard sellingWindow={result.sellingWindow} />
              <MarketMap
                farmerLat={input.latitude}
                farmerLon={input.longitude}
                markets={result.markets}
              />
            </div>

            <MarketComparison markets={result.markets} />
            <RevenueScenarioCard revenue={result.revenue} />

            <div className="grid gap-6 lg:grid-cols-[minmax(0,1.4fr)_minmax(0,0.8fr)] lg:items-start">
              <RecommendationExplanation
                items={result.explanation}
                combinedDecision={result.combinedDecision}
              />
              <ConfidenceBreakdownCard confidence={result.confidence} />
            </div>
          </>
        ) : (
          <Card>
            <CardHeader>
              <CardTitle>No recommendation yet</CardTitle>
              <CardDescription>
                Complete the steps above and click &quot;Get Best Selling Recommendation&quot; to
                load live price, demand, and market results.
              </CardDescription>
            </CardHeader>
          </Card>
        )}
      </section>

      {/* Freshness & spoilage — always available */}
      <section className="space-y-4">
        <div>
          <h3 className="font-heading text-lg font-medium">Crop condition</h3>
          <p className="text-sm text-muted-foreground">
            Optional image freshness check and spoilage risk context.
          </p>
        </div>
        <div className="grid gap-6 lg:grid-cols-2 lg:items-start">
          <div className="flex min-w-0 flex-col gap-4">
            <FreshnessCard freshness={result.freshness} loading={isAnalyzing} />
            <FreshnessUpload onAnalyze={handleFreshnessAnalyze} isAnalyzing={freshnessAnalyzing} />
          </div>
          <SpoilageRiskCard spoilage={result.spoilage} loading={isAnalyzing} />
        </div>
      </section>
    </div>
  )
}
