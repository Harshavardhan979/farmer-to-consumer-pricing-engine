import { type FormEvent } from "react"

import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Field, FieldGroup, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import { CropSelect } from "@/components/crops/CropSelect"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { formatPricePerQuintal } from "@/lib/format"
import type { FarmerInput } from "@/types/decision"

const VARIETY_OPTIONS = ["Local", "Hybrid", "Grade A"]
const STORAGE_OPTIONS = ["No cold storage", "Room storage", "Cold storage"]
const TRANSPORT_OPTIONS = ["Available", "Limited", "Not available"]

type FarmerInputPanelProps = {
  input: FarmerInput
  onChange: (patch: Partial<FarmerInput>) => void
  onSubmit: () => void
  isAnalyzing?: boolean
}

export function FarmerInputPanel({
  input,
  onChange,
  onSubmit,
  isAnalyzing = false,
}: FarmerInputPanelProps) {
  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    onSubmit()
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Farmer Input</CardTitle>
        <CardDescription>
          Update crop details and run the full AgriPrice AI analysis pipeline.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit}>
          <FieldGroup className="grid gap-4 sm:grid-cols-2">
            <Field>
              <FieldLabel>Crop</FieldLabel>
              <CropSelect
                value={input.crop}
                onValueChange={(crop) => onChange({ crop })}
              />
            </Field>
            <Field>
              <FieldLabel>Variety</FieldLabel>
              <Select
                value={input.variety}
                onValueChange={(value) => {
                  if (value) onChange({ variety: value })
                }}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {VARIETY_OPTIONS.map((variety) => (
                    <SelectItem key={variety} value={variety}>{variety}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </Field>
            <Field>
              <FieldLabel>Quantity (kg)</FieldLabel>
              <Input
                type="number"
                min={1}
                value={input.quantityKg}
                onChange={(event) => onChange({ quantityKg: Number(event.target.value) })}
              />
            </Field>
            <Field>
              <FieldLabel>Harvest date</FieldLabel>
              <Input
                type="date"
                value={input.harvestDate}
                onChange={(event) => onChange({ harvestDate: event.target.value })}
              />
            </Field>
            <Field className="sm:col-span-2">
              <FieldLabel>Location</FieldLabel>
              <Input
                value={input.location}
                onChange={(event) => onChange({ location: event.target.value })}
              />
            </Field>
            <Field>
              <FieldLabel>Minimum acceptable price</FieldLabel>
              <Input
                type="number"
                min={0}
                value={input.minPricePerQuintal}
                onChange={(event) =>
                  onChange({ minPricePerQuintal: Number(event.target.value) })
                }
              />
              <p className="mt-1 text-xs text-muted-foreground">
                {formatPricePerQuintal(input.minPricePerQuintal)}
              </p>
            </Field>
            <Field>
              <FieldLabel>Storage</FieldLabel>
              <Select
                value={input.storage}
                onValueChange={(value) => {
                  if (value) onChange({ storage: value })
                }}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {STORAGE_OPTIONS.map((option) => (
                    <SelectItem key={option} value={option}>{option}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </Field>
            <Field>
              <FieldLabel>Transport</FieldLabel>
              <Select
                value={input.transport}
                onValueChange={(value) => {
                  if (value) onChange({ transport: value })
                }}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {TRANSPORT_OPTIONS.map((option) => (
                    <SelectItem key={option} value={option}>{option}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </Field>
          </FieldGroup>
          <Button type="submit" className="mt-6 w-full sm:w-auto" disabled={isAnalyzing}>
            {isAnalyzing ? "Analyzing..." : "Analyze & Recommend"}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
