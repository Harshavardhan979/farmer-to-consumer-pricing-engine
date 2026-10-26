import { useEffect, useState } from "react"

import {
  Field,
  FieldDescription,
  FieldGroup,
  FieldLabel,
} from "@/components/ui/field"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { CropThumbnail } from "@/components/crops/CropThumbnail"
import { getActiveCrops } from "@/services/crops"
import { getDistricts, getMarkets, getStates } from "@/services/markets"
import type { Crop } from "@/types/api"

type LocationCascadeSelectProps = {
  cropId: string
  state: string
  district: string
  marketId: string
  onCropChange: (value: string) => void
  onStateChange: (value: string) => void
  onDistrictChange: (value: string) => void
  onMarketChange: (value: string) => void
}

export function LocationCascadeSelect({
  cropId,
  state,
  district,
  marketId,
  onCropChange,
  onStateChange,
  onDistrictChange,
  onMarketChange,
}: LocationCascadeSelectProps) {
  const [crops, setCrops] = useState<Crop[]>([])
  const [states, setStates] = useState<string[]>([])
  const [districts, setDistricts] = useState<string[]>([])
  const [markets, setMarkets] = useState<{ id: number; name: string }[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    getActiveCrops()
      .then((data) => {
        if (!cancelled) {
          setCrops(data)
          setError(null)
        }
      })
      .catch((err: Error) => {
        if (!cancelled) setError(err.message)
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [])

  useEffect(() => {
    let cancelled = false
    getStates()
      .then((data) => {
        if (!cancelled) setStates(data)
      })
      .catch(() => {
        if (!cancelled) setStates([])
      })
    return () => {
      cancelled = true
    }
  }, [])

  useEffect(() => {
    if (!state) {
      setDistricts([])
      return
    }
    let cancelled = false
    getDistricts(state)
      .then((data) => {
        if (!cancelled) setDistricts(data)
      })
      .catch(() => {
        if (!cancelled) setDistricts([])
      })
    return () => {
      cancelled = true
    }
  }, [state])

  useEffect(() => {
    if (!state || !district) {
      setMarkets([])
      return
    }
    let cancelled = false
    getMarkets({ state, district })
      .then((data) => {
        if (!cancelled) setMarkets(data.map((market) => ({ id: market.id, name: market.name })))
      })
      .catch(() => {
        if (!cancelled) setMarkets([])
      })
    return () => {
      cancelled = true
    }
  }, [state, district])

  return (
    <FieldGroup className="grid gap-4 md:grid-cols-2">
      <Field>
        <FieldLabel>Commodity</FieldLabel>
        <Select
          value={cropId}
          onValueChange={(value) => onCropChange(String(value))}
          disabled={loading || crops.length === 0}
        >
          <SelectTrigger className="w-full">
            <SelectValue placeholder="Select commodity" />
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
        <FieldLabel>State</FieldLabel>
        <Select
          value={state}
          onValueChange={(value) => {
            onStateChange(String(value))
            onDistrictChange("")
            onMarketChange("")
          }}
          disabled={states.length === 0}
        >
          <SelectTrigger className="w-full">
            <SelectValue placeholder="Select state" />
          </SelectTrigger>
          <SelectContent>
            {states.map((item) => (
              <SelectItem key={item} value={item}>
                {item}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </Field>

      <Field>
        <FieldLabel>District</FieldLabel>
        <Select
          value={district}
          onValueChange={(value) => {
            onDistrictChange(String(value))
            onMarketChange("")
          }}
          disabled={!state || districts.length === 0}
        >
          <SelectTrigger className="w-full">
            <SelectValue placeholder="Select district" />
          </SelectTrigger>
          <SelectContent>
            {districts.map((item) => (
              <SelectItem key={item} value={item}>
                {item}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </Field>

      <Field>
        <FieldLabel>Market</FieldLabel>
        <Select
          value={marketId}
          onValueChange={(value) => onMarketChange(String(value))}
          disabled={!district || markets.length === 0}
        >
          <SelectTrigger className="w-full">
            <SelectValue placeholder="Select market" />
          </SelectTrigger>
          <SelectContent>
            {markets.map((market) => (
              <SelectItem key={market.id} value={String(market.id)}>
                {market.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        {error ? <FieldDescription className="text-destructive">{error}</FieldDescription> : null}
      </Field>
    </FieldGroup>
  )
}
