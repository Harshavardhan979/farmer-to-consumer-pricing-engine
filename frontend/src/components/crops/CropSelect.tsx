import { CropThumbnail } from "@/components/crops/CropThumbnail"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { useActiveCrops } from "@/hooks/useActiveCrops"
import type { CropCategory } from "@/types/api"

const CATEGORY_ORDER: CropCategory[] = [
  "VEGETABLE",
  "FRUIT",
  "CEREAL",
  "PULSE",
  "SPICE",
  "OTHER",
]

const CATEGORY_LABELS: Record<CropCategory, string> = {
  VEGETABLE: "Vegetables",
  FRUIT: "Fruits",
  CEREAL: "Cereals",
  PULSE: "Pulses",
  SPICE: "Spices",
  OTHER: "Other",
}

type CropSelectProps = {
  value: string
  onValueChange: (cropName: string) => void
  disabled?: boolean
  triggerClassName?: string
}

export function CropSelect({
  value,
  onValueChange,
  disabled,
  triggerClassName,
}: CropSelectProps) {
  const { crops, loading, error } = useActiveCrops()
  const selected = crops.find((crop) => crop.name === value)

  const grouped = CATEGORY_ORDER.map((category) => ({
    category,
    label: CATEGORY_LABELS[category],
    items: crops.filter((crop) => crop.category === category),
  })).filter((group) => group.items.length > 0)

  const uncategorized = crops.filter((crop) => !crop.category || !CATEGORY_ORDER.includes(crop.category))

  return (
    <Select
      value={value}
      onValueChange={(next) => next && onValueChange(next)}
      disabled={disabled || loading || crops.length === 0}
    >
      <SelectTrigger className={triggerClassName ?? "w-full"}>
        {selected ? (
          <span className="flex min-w-0 items-center gap-2">
            <CropThumbnail code={selected.code} name={selected.name} />
            <span className="truncate">{selected.name}</span>
          </span>
        ) : (
          <SelectValue placeholder={loading ? "Loading crops…" : "Select crop"} />
        )}
      </SelectTrigger>
      <SelectContent className="max-h-80">
        {error ? (
          <p className="px-2 py-1.5 text-xs text-destructive">{error}</p>
        ) : null}
        {grouped.map((group) => (
          <div key={group.category}>
            <p className="px-2 py-1 text-xs font-medium text-muted-foreground">{group.label}</p>
            {group.items.map((crop) => (
              <SelectItem key={crop.id} value={crop.name}>
                <CropThumbnail code={crop.code} name={crop.name} />
                <span>{crop.name}</span>
              </SelectItem>
            ))}
          </div>
        ))}
        {uncategorized.map((crop) => (
          <SelectItem key={crop.id} value={crop.name}>
            <CropThumbnail code={crop.code} name={crop.name} />
            <span>{crop.name}</span>
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}
