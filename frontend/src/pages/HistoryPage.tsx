import { useEffect, useState } from "react"
import { Link } from "react-router-dom"
import { format, parseISO } from "date-fns"

import { CropLabel } from "@/components/crops/CropLabel"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import type { HistoryRow } from "@/data/demo"
import { formatPricePerKg, formatQuantity } from "@/lib/format"
import { fetchRecommendationHistory } from "@/services/recommendations"

export function HistoryPage() {
  const [rows, setRows] = useState<HistoryRow[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchRecommendationHistory()
      .then(setRows)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load history"))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="mx-auto max-w-6xl space-y-4">
      <p className="text-sm text-muted-foreground">
        Dashboard recommendations are saved in this browser. Batch recommendations are stored in
        your account on the server.
      </p>

      {error ? <p className="text-sm text-destructive">{error}</p> : null}
      {loading ? (
        <p className="text-sm text-muted-foreground">Loading recommendation history…</p>
      ) : rows.length === 0 ? (
        <div className="rounded-lg border bg-muted/30 px-4 py-6 text-sm text-muted-foreground">
          <p className="font-medium text-foreground">No recommendations yet</p>
          <p className="mt-2">
            Run <strong>Get Best Selling Recommendation</strong> on the dashboard, or add a produce
            batch and click <strong>Get AI recommendation</strong> on My Produce.
          </p>
        </div>
      ) : null}

      {rows.length > 0 ? (
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Date</TableHead>
              <TableHead>Crop</TableHead>
              <TableHead>Quantity</TableHead>
              <TableHead>Price (₹/kg)</TableHead>
              <TableHead>Market</TableHead>
              <TableHead>Selling window</TableHead>
              <TableHead>Status</TableHead>
              <TableHead />
            </TableRow>
          </TableHeader>
          <TableBody>
            {rows.map((row) => (
              <TableRow key={row.id}>
                <TableCell>{format(parseISO(row.date), "dd MMM yyyy, HH:mm")}</TableCell>
                <TableCell>
                  <CropLabel name={row.crop} titleClassName="text-sm font-normal" />
                </TableCell>
                <TableCell>{row.quantityKg ? formatQuantity(row.quantityKg) : "—"}</TableCell>
                <TableCell>{formatPricePerKg(row.recommendedPricePerKg)}</TableCell>
                <TableCell>{row.recommendedMarket}</TableCell>
                <TableCell className="max-w-[200px] truncate">{row.sellingTime}</TableCell>
                <TableCell>
                  <Badge variant="secondary">{row.status}</Badge>
                </TableCell>
                <TableCell>
                  <Button
                    size="sm"
                    variant="outline"
                    render={<Link to={`/recommendation/${row.id}`} />}
                  >
                    View
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      ) : null}
    </div>
  )
}
