import { useState } from "react"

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

const STEPS = [
  "Crop",
  "Quantity",
  "Harvest",
  "Location",
  "Min Price",
  "Storage",
  "Transport",
  "Image",
] as const

const VARIETY_OPTIONS = ["Local", "Hybrid", "Grade A"]
const STORAGE_OPTIONS = ["No cold storage", "Room storage", "Cold storage"]
const TRANSPORT_OPTIONS = ["Available", "Limited", "Not available"]

type FarmerWizardProps = {
  input: FarmerInput
  onChange: (patch: Partial<FarmerInput>) => void
  onSubmit: () => void
  isAnalyzing?: boolean
}

export function FarmerWizard({ input, onChange, onSubmit, isAnalyzing = false }: FarmerWizardProps) {
  const [step, setStep] = useState(0)
  const [imageFile, setImageFile] = useState<File | null>(null)

  function next() {
    if (step < STEPS.length - 1) setStep(step + 1)
  }
  function back() {
    if (step > 0) setStep(step - 1)
  }

  function captureLocation() {
    if (!navigator.geolocation) return
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        onChange({
          latitude: pos.coords.latitude,
          longitude: pos.coords.longitude,
          location: `${pos.coords.latitude.toFixed(4)}, ${pos.coords.longitude.toFixed(4)}`,
        })
      },
      () => {},
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Get Best Selling Recommendation</CardTitle>
        <CardDescription>
          Step {step + 1} of {STEPS.length}: {STEPS[step]}
        </CardDescription>
        <div className="flex gap-1 pt-2">
          {STEPS.map((_, i) => (
            <div
              key={i}
              className={`h-1 flex-1 rounded-full ${i <= step ? "bg-primary" : "bg-muted"}`}
            />
          ))}
        </div>
      </CardHeader>
      <CardContent>
        <FieldGroup className="gap-4">
          {step === 0 && (
            <>
              <Field>
                <FieldLabel>Crop</FieldLabel>
                <CropSelect
                  value={input.crop}
                  onValueChange={(crop) => onChange({ crop })}
                />
              </Field>
              <Field>
                <FieldLabel>Variety</FieldLabel>
                <Select value={input.variety} onValueChange={(v) => v && onChange({ variety: v })}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>
                    {VARIETY_OPTIONS.map((v) => <SelectItem key={v} value={v}>{v}</SelectItem>)}
                  </SelectContent>
                </Select>
              </Field>
            </>
          )}
          {step === 1 && (
            <Field>
              <FieldLabel>Quantity (kg)</FieldLabel>
              <Input type="number" min={1} value={input.quantityKg}
                onChange={(e) => onChange({ quantityKg: Number(e.target.value) })} />
            </Field>
          )}
          {step === 2 && (
            <Field>
              <FieldLabel>Harvest date</FieldLabel>
              <Input type="date" value={input.harvestDate}
                onChange={(e) => onChange({ harvestDate: e.target.value })} />
            </Field>
          )}
          {step === 3 && (
            <>
              <Field>
                <FieldLabel>Location</FieldLabel>
                <Input value={input.location}
                  onChange={(e) => onChange({ location: e.target.value })} />
              </Field>
              <Button type="button" variant="outline" onClick={captureLocation}>
                Use my GPS location
              </Button>
              {input.latitude && input.longitude ? (
                <p className="text-xs text-muted-foreground">
                  Coordinates: {input.latitude.toFixed(4)}, {input.longitude.toFixed(4)}
                </p>
              ) : null}
            </>
          )}
          {step === 4 && (
            <Field>
              <FieldLabel>Minimum acceptable price (₹/quintal)</FieldLabel>
              <Input type="number" min={0} value={input.minPricePerQuintal}
                onChange={(e) => onChange({ minPricePerQuintal: Number(e.target.value) })} />
              <p className="mt-1 text-xs text-muted-foreground">
                {formatPricePerQuintal(input.minPricePerQuintal)}
              </p>
            </Field>
          )}
          {step === 5 && (
            <Field>
              <FieldLabel>Storage availability</FieldLabel>
              <Select value={input.storage} onValueChange={(v) => v && onChange({ storage: v })}>
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  {STORAGE_OPTIONS.map((o) => <SelectItem key={o} value={o}>{o}</SelectItem>)}
                </SelectContent>
              </Select>
            </Field>
          )}
          {step === 6 && (
            <Field>
              <FieldLabel>Transport availability</FieldLabel>
              <Select value={input.transport} onValueChange={(v) => v && onChange({ transport: v })}>
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  {TRANSPORT_OPTIONS.map((o) => <SelectItem key={o} value={o}>{o}</SelectItem>)}
                </SelectContent>
              </Select>
            </Field>
          )}
          {step === 7 && (
            <Field>
              <FieldLabel>Optional crop image</FieldLabel>
              <Input type="file" accept="image/jpeg,image/png,image/webp"
                onChange={(e) => setImageFile(e.target.files?.[0] ?? null)} />
              {imageFile ? (
                <p className="text-xs text-muted-foreground">{imageFile.name}</p>
              ) : (
                <p className="text-xs text-muted-foreground">Skip if not available</p>
              )}
            </Field>
          )}
        </FieldGroup>

        <div className="mt-6 flex justify-between">
          <Button type="button" variant="outline" onClick={back} disabled={step === 0}>
            Back
          </Button>
          {step < STEPS.length - 1 ? (
            <Button type="button" onClick={next}>Next</Button>
          ) : (
            <Button type="button" onClick={onSubmit} disabled={isAnalyzing}>
              {isAnalyzing ? "Analyzing..." : "Get Best Selling Recommendation"}
            </Button>
          )}
        </div>
      </CardContent>
    </Card>
  )
}
