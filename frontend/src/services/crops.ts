import { apiRequest } from "@/lib/api"
import type { Crop, CropCategory } from "@/types/api"

export function getActiveCrops(category?: CropCategory) {
  const params = new URLSearchParams({ is_active: "true" })
  if (category) {
    params.set("category", category)
  }
  return apiRequest<Crop[]>(`/api/v1/crops?${params.toString()}`)
}
