import { useCallback, useEffect, useState } from "react"
import { Link, useNavigate } from "react-router-dom"

import { CropLabel } from "@/components/crops/CropLabel"
import { AddProduceBatchForm } from "@/components/produce/AddProduceBatchForm"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import type { ProduceBatch } from "@/data/demo"
import { formatQuantity } from "@/lib/format"
import { getAccessToken } from "@/lib/api"
import { fetchProduceBatches, recommendProduceBatch } from "@/services/produce"

export function ProducePage() {
  const navigate = useNavigate()
  const [batches, setBatches] = useState<ProduceBatch[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [recommendingId, setRecommendingId] = useState<string | null>(null)

  const loadBatches = useCallback(() => {
    if (!getAccessToken()) {
      setBatches([])
      setLoading(false)
      return
    }
    setLoading(true)
    fetchProduceBatches()
      .then(setBatches)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load produce"))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    loadBatches()
  }, [loadBatches])

  async function handleRecommend(batchId: string) {
    setRecommendingId(batchId)
    setError(null)
    try {
      const { recommendationId } = await recommendProduceBatch(batchId)
      navigate(`/recommendation/${recommendationId}`)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Recommendation failed")
    } finally {
      setRecommendingId(null)
    }
  }

  const isLoggedIn = Boolean(getAccessToken())

  return (
    <div className="mx-auto max-w-6xl space-y-8">
      {!isLoggedIn ? (
        <div className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-950">
          Sign in to save produce batches and server-side recommendations.{" "}
          <Link to="/login" className="font-medium underline">Log in</Link>
        </div>
      ) : (
        <AddProduceBatchForm onCreated={loadBatches} />
      )}

      {error ? <p className="text-sm text-destructive">{error}</p> : null}

      <div>
        <h3 className="font-heading text-lg font-medium">Your batches</h3>
        <p className="text-sm text-muted-foreground">
          Run AI recommendation on a batch to save results in History.
        </p>
      </div>

      {loading ? (
        <p className="text-sm text-muted-foreground">Loading produce batches…</p>
      ) : batches.length === 0 ? (
        <p className="text-sm text-muted-foreground">
          No batches yet — add one using the form above.
        </p>
      ) : null}

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {batches.map((batch) => (
          <Card key={batch.id}>
            <CardHeader>
              <CardTitle className="flex items-center">
                <CropLabel
                  name={batch.crop}
                  code={batch.cropCode}
                  size="md"
                  titleClassName="text-base font-semibold"
                />
              </CardTitle>
              <CardDescription>{formatQuantity(batch.quantityKg)}</CardDescription>
            </CardHeader>
            <CardContent className="space-y-2 text-sm">
              <p>Harvest: {batch.harvestDate}</p>
              <p>Freshness: {batch.freshnessPercent}%</p>
              <p>Storage: {batch.storage}</p>
              <p>
                Spoilage risk:{" "}
                <Badge variant="secondary">{batch.spoilageRisk}</Badge>
              </p>
            </CardContent>
            <CardFooter className="flex flex-wrap gap-2">
              <Button
                size="sm"
                onClick={() => handleRecommend(batch.id)}
                disabled={recommendingId === batch.id}
              >
                {recommendingId === batch.id ? "Running…" : "Get AI recommendation"}
              </Button>
              <Button size="sm" variant="outline" render={<Link to={`/produce/${batch.id}`} />}>
                Details
              </Button>
              <Button size="sm" variant="ghost" render={<Link to="/dashboard" />}>
                Quick analyze
              </Button>
            </CardFooter>
          </Card>
        ))}
      </div>
    </div>
  )
}
