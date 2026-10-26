import { useEffect, useState } from "react"
import { Link, useParams } from "react-router-dom"
import { format, parseISO } from "date-fns"
import { CartesianGrid, Line, LineChart, XAxis, YAxis } from "recharts"

import { CropLabel } from "@/components/crops/CropLabel"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { ChartContainer, ChartTooltip, ChartTooltipContent } from "@/components/ui/chart"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import type { HistoryRow, ProduceBatch } from "@/data/demo"
import { formatPricePerKg, formatQuantity } from "@/lib/format"
import { fetchProduceById } from "@/services/produce"
import { fetchRecommendationHistory } from "@/services/recommendations"

const priceConfig = {
  price: { label: "Price (₹/kg)", color: "var(--chart-2)" },
}

const freshnessConfig = {
  freshness: { label: "Freshness %", color: "var(--chart-3)" },
}

export function ProduceDetailsPage() {
  const { id } = useParams()
  const [batch, setBatch] = useState<ProduceBatch | undefined>()
  const [recs, setRecs] = useState<HistoryRow[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!id) {
      setLoading(false)
      return
    }
    Promise.all([fetchProduceById(id), fetchRecommendationHistory()])
      .then(([found, history]) => {
        setBatch(found)
        setRecs(history.filter((row) => found && row.crop.includes(String(found.id))))
      })
      .finally(() => setLoading(false))
  }, [id])

  if (loading) {
    return <p className="text-sm text-muted-foreground">Loading batch…</p>
  }

  if (!batch) {
    return <p>Produce batch not found.</p>
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h2 className="font-heading text-2xl font-medium">
            <CropLabel
              name={batch.crop}
              code={batch.cropCode}
              size="lg"
              titleClassName="text-2xl font-medium"
            />
          </h2>
          <p className="text-muted-foreground">{formatQuantity(batch.quantityKg)}</p>
        </div>
        <Button render={<Link to="/analyze" />}>Analyze</Button>
      </div>

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <Card>
          <CardHeader>
            <CardDescription>Harvest Date</CardDescription>
            <CardTitle>{format(parseISO(batch.harvestDate), "dd MMM yyyy")}</CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader>
            <CardDescription>Harvest Age</CardDescription>
            <CardTitle>{batch.harvestAgeDays} days</CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader>
            <CardDescription>Current Freshness</CardDescription>
            <CardTitle>{batch.freshnessPercent}%</CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader>
            <CardDescription>Estimated Shelf Life</CardDescription>
            <CardTitle>{batch.estimatedShelfLifeDays} days</CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader>
            <CardDescription>Spoilage Risk</CardDescription>
            <CardTitle>
              <Badge variant="secondary">{batch.spoilageRisk}</Badge>
            </CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader>
            <CardDescription>Storage</CardDescription>
            <CardTitle>{batch.storage}</CardTitle>
          </CardHeader>
        </Card>
      </section>

      <Tabs defaultValue="price">
        <TabsList>
          <TabsTrigger value="price">Price History</TabsTrigger>
          <TabsTrigger value="freshness">Freshness</TabsTrigger>
          <TabsTrigger value="recommendations">AI Recommendations</TabsTrigger>
          <TabsTrigger value="sales">Selling History</TabsTrigger>
        </TabsList>
        <TabsContent value="price">
          <Card>
            <CardHeader>
              <CardTitle>Price History</CardTitle>
              <CardDescription>Historical mandi prices when synced to your account</CardDescription>
            </CardHeader>
            <CardContent>
              <ChartContainer config={priceConfig} className="h-64 w-full">
                <LineChart data={[]}>
                  <CartesianGrid vertical={false} />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <ChartTooltip content={<ChartTooltipContent />} />
                  <Line dataKey="price" stroke="var(--color-price)" strokeWidth={2} />
                </LineChart>
              </ChartContainer>
            </CardContent>
          </Card>
        </TabsContent>
        <TabsContent value="freshness">
          <Card>
            <CardHeader>
              <CardTitle>Freshness</CardTitle>
              <CardDescription>Freshness records from uploads and batch readings</CardDescription>
            </CardHeader>
            <CardContent>
              <ChartContainer config={freshnessConfig} className="h-64 w-full">
                <LineChart data={[]}>
                  <CartesianGrid vertical={false} />
                  <XAxis dataKey="date" />
                  <YAxis domain={[0, 100]} />
                  <ChartTooltip content={<ChartTooltipContent />} />
                  <Line dataKey="freshness" stroke="var(--color-freshness)" strokeWidth={2} />
                </LineChart>
              </ChartContainer>
            </CardContent>
          </Card>
        </TabsContent>
        <TabsContent value="recommendations">
          <Card>
            <CardHeader>
              <CardTitle>AI Recommendations</CardTitle>
            </CardHeader>
            <CardContent>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Date</TableHead>
                    <TableHead>Price</TableHead>
                    <TableHead>Market</TableHead>
                    <TableHead>Time</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {recs.map((row) => (
                    <TableRow key={row.id}>
                      <TableCell>{format(parseISO(row.date), "dd MMM yyyy")}</TableCell>
                      <TableCell>{formatPricePerKg(row.recommendedPricePerKg)}</TableCell>
                      <TableCell>{row.recommendedMarket}</TableCell>
                      <TableCell>{row.sellingTime}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </TabsContent>
        <TabsContent value="sales">
          <Card>
            <CardHeader>
              <CardTitle>Selling History</CardTitle>
              <CardDescription>Recorded transactions from the API</CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">No sales recorded for this batch yet.</p>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}
