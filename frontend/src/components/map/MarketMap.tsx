import { MapPin } from "lucide-react"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import type { MarketOption } from "@/types/decision"

type MarketMapProps = {
  farmerLat?: number | null
  farmerLon?: number | null
  markets: MarketOption[]
  recommendedMarketId?: string
}

export function MarketMap({
  farmerLat,
  farmerLon,
  markets,
  recommendedMarketId,
}: MarketMapProps) {
  const recommended = markets.find(
    (m) => m.status === "recommended" || (recommendedMarketId && m.name === recommendedMarketId)
  )
  const alternatives = markets.filter((m) => m.status === "alternative")



  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <MapPin className="size-4" />
          Market Locations
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="relative flex min-h-[200px] flex-col items-center justify-center rounded-lg border bg-muted/30 p-6">
          <div className="w-full max-w-sm space-y-3 text-center">
            {farmerLat && farmerLon ? (
              <p className="text-sm">
                <span className="font-medium">Your location:</span>{" "}
                {farmerLat.toFixed(4)}, {farmerLon.toFixed(4)}
              </p>
            ) : null}
            {recommended ? (
              <div className="rounded-lg border-2 border-primary bg-primary/5 px-4 py-2">
                <p className="text-sm font-medium text-primary">Recommended: {recommended.name}</p>
                <p className="text-xs text-muted-foreground">{recommended.distanceKm} km away</p>
              </div>
            ) : null}
            {alternatives.length > 0 ? (
              <div className="space-y-1">
                <p className="text-xs text-muted-foreground">Alternatives:</p>
                {alternatives.map((m) => (
                  <p key={m.id} className="text-xs">
                    {m.name} — {m.distanceKm} km
                  </p>
                ))}
              </div>
            ) : null}
            {markets.length === 0 ? (
              <p className="text-xs text-muted-foreground">
                Run a recommendation to see markets and distances here.
              </p>
            ) : null}
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
