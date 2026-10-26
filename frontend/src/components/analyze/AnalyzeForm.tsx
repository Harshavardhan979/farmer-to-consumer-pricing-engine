import { useMemo, useState, type FormEvent } from "react"
import { differenceInCalendarDays } from "date-fns"

import { HarvestDatePicker } from "@/components/analyze/HarvestDatePicker"
import { LocationCascadeSelect } from "@/components/location/LocationCascadeSelect"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import {
  Field,
  FieldDescription,
  FieldGroup,
  FieldLabel,
} from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Slider } from "@/components/ui/slider"
import { formatPricePerKg } from "@/lib/format"
import { DEMO_STORAGE_OPTIONS } from "@/data/demo"
import { predictPrice } from "@/services/predictions"
import type { PricePredictionResponse } from "@/types/api"

export function AnalyzeForm() {
  const [cropId, setCropId] = useState("")
  const [state, setState] = useState("")
  const [district, setDistrict] = useState("")
  const [marketId, setMarketId] = useState("")
  const [quantity, setQuantity] = useState("500")
  const [harvestDate, setHarvestDate] = useState<Date | undefined>(new Date())
  const [freshness, setFreshness] = useState(87)
  const [storage, setStorage] = useState("room")
  const [minPrice, setMinPrice] = useState("30")
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [prediction, setPrediction] = useState<PricePredictionResponse | null>(null)

  const harvestAge = useMemo(() => {
    if (!harvestDate) return null
    return Math.max(0, differenceInCalendarDays(new Date(), harvestDate))
  }, [harvestDate])

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    setError(null)

    if (!cropId || !marketId) {
      setError("Select a commodity and market before predicting price.")
      return
    }

    setSubmitting(true)
    try {
      const result = await predictPrice({
        crop_id: Number(cropId),
        market_id: Number(marketId),
      })
      setPrediction(result)
    } catch (err) {
      setPrediction(null)
      setError(err instanceof Error ? err.message : "Price prediction failed")
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <form onSubmit={onSubmit} className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Commodity and Market</CardTitle>
          <CardDescription>
            Select commodity, state, district, and market for price prediction.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <LocationCascadeSelect
            cropId={cropId}
            state={state}
            district={district}
            marketId={marketId}
            onCropChange={setCropId}
            onStateChange={setState}
            onDistrictChange={setDistrict}
            onMarketChange={setMarketId}
          />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Produce Details</CardTitle>
          <CardDescription>Optional context for future recommendations.</CardDescription>
        </CardHeader>
        <CardContent>
          <FieldGroup className="grid gap-4 md:grid-cols-3">
            <Field>
              <FieldLabel htmlFor="quantity">Quantity</FieldLabel>
              <Input
                id="quantity"
                inputMode="decimal"
                value={quantity}
                onChange={(event) => setQuantity(event.target.value)}
              />
            </Field>
            <Field>
              <FieldLabel>Unit</FieldLabel>
              <Input value="kg" readOnly />
            </Field>
            <Field>
              <FieldLabel>Harvest Date</FieldLabel>
              <HarvestDatePicker date={harvestDate} onChange={setHarvestDate} />
              <FieldDescription>
                {harvestAge === null ? "Select a harvest date" : `${harvestAge} days since harvest`}
              </FieldDescription>
            </Field>
          </FieldGroup>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Freshness</CardTitle>
        </CardHeader>
        <CardContent>
          <Field>
            <FieldLabel>Freshness {freshness}%</FieldLabel>
            <Slider
              min={0}
              max={100}
              value={[freshness]}
              onValueChange={(value) => {
                const next = Array.isArray(value) ? value[0] : value
                setFreshness(Number(next))
              }}
            />
          </Field>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Storage and Minimum Price</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-4 md:grid-cols-2">
          <Field>
            <Select value={storage} onValueChange={(value) => setStorage(String(value))}>
              <SelectTrigger className="w-full">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {DEMO_STORAGE_OPTIONS.map((option) => (
                  <SelectItem key={option.value} value={option.value}>
                    {option.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </Field>
          <Field>
            <FieldLabel htmlFor="min-price">Minimum acceptable price (₹ / kg)</FieldLabel>
            <Input
              id="min-price"
              inputMode="decimal"
              value={minPrice}
              onChange={(event) => setMinPrice(event.target.value)}
            />
          </Field>
        </CardContent>
      </Card>

      {error ? <p className="text-sm text-destructive">{error}</p> : null}

      <Button type="submit" size="lg" disabled={submitting}>
        {submitting ? "Predicting..." : "Predict Next-Day Price"}
      </Button>

      {prediction ? (
        <Card className="border-primary/20">
          <CardHeader>
            <CardDescription>Selected commodity</CardDescription>
            <CardTitle>{prediction.commodity}</CardTitle>
            <CardDescription className="pt-2">
              {prediction.market}
              {prediction.district ? ` · ${prediction.district}` : ""}
              {prediction.state ? ` · ${prediction.state}` : ""}
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            <p className="text-sm text-muted-foreground">Predicted next-day price</p>
            <p className="text-4xl font-medium tabular-nums">
              {formatPricePerKg(Number(prediction.predicted_price))}
            </p>
            {prediction.confidence ? (
              <p className="text-sm text-muted-foreground">
                Confidence: {(Number(prediction.confidence) * 100).toFixed(0)}%
              </p>
            ) : null}
            {prediction.warnings.length > 0 ? (
              <p className="text-sm text-muted-foreground">{prediction.warnings.join(" ")}</p>
            ) : null}
          </CardContent>
        </Card>
      ) : null}
    </form>
  )
}
