import { useEffect, useState } from "react"
import { format } from "date-fns"

import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Field, FieldGroup, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { CropThumbnail } from "@/components/crops/CropThumbnail"
import { getActiveCrops } from "@/services/crops"
import { createProduceBatch } from "@/services/produce"
import type { Crop } from "@/types/api"

type AddProduceBatchFormProps = {
  onCreated: () => void
}

export function AddProduceBatchForm({ onCreated }: AddProduceBatchFormProps) {
  const [crops, setCrops] = useState<Crop[]>([])
  const [cropId, setCropId] = useState<string>("")
  const [quantityKg, setQuantityKg] = useState(500)
  const [harvestDate, setHarvestDate] = useState(format(new Date(), "yyyy-MM-dd"))
  const [freshness, setFreshness] = useState(85)
  const [minPricePerKg, setMinPricePerKg] = useState(25)
  const [storage, setStorage] = useState("Room storage")
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getActiveCrops()
      .then((list) => {
        setCrops(list)
        if (list[0]) setCropId(String(list[0].id))
      })
      .catch(() => setError("Could not load crops. Run database seed (see setup.md)."))
  }, [])

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault()
    if (!cropId) return
    setSubmitting(true)
    setError(null)
    try {
      await createProduceBatch({
        crop_id: Number(cropId),
        quantity: quantityKg,
        harvest_date: harvestDate,
        initial_freshness: freshness,
        farmer_min_price: minPricePerKg,
        storage_condition: storage,
      })
      onCreated()
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create batch")
    } finally {
      setSubmitting(false)
    }
  }

  const selectedCrop = crops.find((crop) => String(crop.id) === cropId)

  return (
    <Card>
      <CardHeader>
        <CardTitle>Add produce batch</CardTitle>
        <CardDescription>
          Register your harvest to track it and generate saved AI recommendations.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit}>
          <FieldGroup className="grid gap-4 sm:grid-cols-2">
            <Field className="sm:col-span-2">
              <FieldLabel>Crop</FieldLabel>
              <Select value={cropId} onValueChange={(v) => v && setCropId(v)}>
                <SelectTrigger className="w-full">
                  {selectedCrop ? (
                    <span className="flex items-center gap-2">
                      <CropThumbnail code={selectedCrop.code} name={selectedCrop.name} />
                      <span>{selectedCrop.name}</span>
                    </span>
                  ) : (
                    <SelectValue placeholder="Select crop" />
                  )}
                </SelectTrigger>
                <SelectContent>
                  {crops.map((crop) => (
                    <SelectItem key={crop.id} value={String(crop.id)}>
                      <CropThumbnail code={crop.code} name={crop.name} />
                      <span>{crop.name}</span>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </Field>
            <Field>
              <FieldLabel>Quantity (kg)</FieldLabel>
              <Input
                type="number"
                min={1}
                value={quantityKg}
                onChange={(e) => setQuantityKg(Number(e.target.value))}
              />
            </Field>
            <Field>
              <FieldLabel>Harvest date</FieldLabel>
              <Input
                type="date"
                value={harvestDate}
                onChange={(e) => setHarvestDate(e.target.value)}
              />
            </Field>
            <Field>
              <FieldLabel>Freshness (%)</FieldLabel>
              <Input
                type="number"
                min={0}
                max={100}
                value={freshness}
                onChange={(e) => setFreshness(Number(e.target.value))}
              />
            </Field>
            <Field>
              <FieldLabel>Minimum price (₹/kg)</FieldLabel>
              <Input
                type="number"
                min={0}
                step={0.5}
                value={minPricePerKg}
                onChange={(e) => setMinPricePerKg(Number(e.target.value))}
              />
            </Field>
            <Field className="sm:col-span-2">
              <FieldLabel>Storage</FieldLabel>
              <Select value={storage} onValueChange={(v) => v && setStorage(v)}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="No cold storage">No cold storage</SelectItem>
                  <SelectItem value="Room storage">Room storage</SelectItem>
                  <SelectItem value="Cold storage">Cold storage</SelectItem>
                </SelectContent>
              </Select>
            </Field>
          </FieldGroup>
          {error ? <p className="mt-3 text-sm text-destructive">{error}</p> : null}
          <Button type="submit" className="mt-4" disabled={submitting || !cropId}>
            {submitting ? "Saving…" : "Save produce batch"}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
