import type { ReactNode } from "react"
import { Link } from "react-router-dom"

import {
  DemandPredictionCard,
  MarketComparison,
  PricePredictionCard,
} from "@/components/decision"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { CropLabel } from "@/components/crops/CropLabel"
import { getMarketInsights } from "@/services/aiService"
import { formatPricePerQuintal, formatQuantity } from "@/lib/format"

export function MarketsPage() {
  const insights = getMarketInsights()

  return (
    <div className="space-y-8">
      <div>
        <h2 className="font-heading text-2xl font-medium">Market Insights</h2>
        <p className="mt-1 text-muted-foreground">
          Compare mandi prices and market activity signals for your crop and location.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Current context</CardTitle>
          <CardDescription>
            Run an analysis on the dashboard to populate live market insights here.
          </CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <ContextItem label="Crop">
            <CropLabel
              name={insights.input.crop}
              variety={insights.input.variety}
              titleClassName="text-sm font-medium"
            />
          </ContextItem>
          <ContextItem label="Location" value={insights.input.location} />
          <ContextItem label="Quantity" value={formatQuantity(insights.input.quantityKg)} />
          <ContextItem
            label="Current modal price"
            value={formatPricePerQuintal(insights.price.currentPricePerQuintal)}
          />
        </CardContent>
      </Card>

      <MarketComparison markets={insights.markets} />

      <section className="grid gap-6 lg:grid-cols-2">
        <PricePredictionCard price={insights.price} />
        <DemandPredictionCard demand={insights.demand} />
      </section>

      <Card>
        <CardHeader>
          <CardTitle>Need a selling recommendation?</CardTitle>
          <CardDescription>
            The optimizer combines price, market activity, freshness, and spoilage risk on the
            main dashboard.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Button render={<Link to="/dashboard" />}>Open AgriPrice AI dashboard</Button>
        </CardContent>
      </Card>
    </div>
  )
}

function ContextItem({
  label,
  value,
  children,
}: {
  label: string
  value?: string
  children?: ReactNode
}) {
  return (
    <div className="rounded-lg border px-4 py-3">
      <p className="text-xs text-muted-foreground">{label}</p>
      <div className="mt-1 text-sm font-medium">{children ?? value}</div>
    </div>
  )
}
