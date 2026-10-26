import { useEffect, useState } from "react"
import { Link, useParams } from "react-router-dom"

import {
  ConfidenceBreakdownCard,
  RecommendationCard,
  RecommendationExplanation,
  RevenueScenarioCard,
  SellingWindowCard,
} from "@/components/decision"
import { CropLabel } from "@/components/crops/CropLabel"
import { Button } from "@/components/ui/button"
import { createEmptyAnalysisResult } from "@/services/analysisState"
import { fetchRecommendationAnalysis } from "@/services/recommendations"
import type { AnalysisResult } from "@/types/decision"

export function RecommendationPage() {
  const { id } = useParams()
  const [analysis, setAnalysis] = useState<AnalysisResult>(() => createEmptyAnalysisResult())
  const [loading, setLoading] = useState(true)
  const [notFound, setNotFound] = useState(false)

  useEffect(() => {
    if (!id) {
      setLoading(false)
      setNotFound(true)
      return
    }
    setLoading(true)
    setNotFound(false)
    fetchRecommendationAnalysis(id)
      .then((result) => {
        if (result) {
          setAnalysis(result)
        } else {
          setNotFound(true)
        }
      })
      .finally(() => setLoading(false))
  }, [id])

  if (loading) {
    return <p className="text-sm text-muted-foreground">Loading recommendation…</p>
  }

  if (notFound) {
    return (
      <div className="space-y-4">
        <p className="text-muted-foreground">Recommendation not found or expired.</p>
        <Button render={<Link to="/history" />}>Back to history</Button>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      <div>
        <h2 className="font-heading text-2xl font-medium">AI Selling Recommendation</h2>
        <p className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-muted-foreground">
          <CropLabel
            name={analysis.input.crop}
            variety={analysis.input.variety}
            titleClassName="text-sm font-normal text-muted-foreground"
          />
          <span aria-hidden>·</span>
          <span>{analysis.input.quantityKg.toLocaleString("en-IN")} kg</span>
          <span aria-hidden>·</span>
          <span>{analysis.input.location}</span>
        </p>
      </div>

      <RecommendationCard recommendation={analysis.recommendation} />
      <SellingWindowCard sellingWindow={analysis.sellingWindow} />
      <RevenueScenarioCard revenue={analysis.revenue} />

      <section className="grid gap-6 lg:grid-cols-[minmax(0,1.4fr)_minmax(0,0.8fr)]">
        <RecommendationExplanation
          items={analysis.explanation}
          combinedDecision={analysis.combinedDecision}
        />
        <ConfidenceBreakdownCard confidence={analysis.confidence} />
      </section>

      <div className="flex flex-wrap gap-3">
        <Button render={<Link to="/analyze" />}>Analyze Again</Button>
        <Button variant="outline" render={<Link to="/dashboard" />}>
          Back to dashboard
        </Button>
      </div>
    </div>
  )
}
