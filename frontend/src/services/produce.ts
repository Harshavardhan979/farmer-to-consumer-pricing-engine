import { apiRequest } from "@/lib/api"
import type { ProduceBatch } from "@/data/demo"
import type { Crop } from "@/types/api"

export type ProduceBatchApi = {
  id: number
  crop_id: number
  quantity: string
  unit: string
  harvest_date: string
  initial_freshness: string
  storage_condition: string | null
  status: string
  farmer_min_price: string
}

export type CreateProduceBatchPayload = {
  crop_id: number
  quantity: number
  harvest_date: string
  initial_freshness: number
  farmer_min_price: number
  storage_condition?: string
}

function mapBatch(row: ProduceBatchApi, cropsById: Map<number, Crop>): ProduceBatch {
  const crop = cropsById.get(row.crop_id)
  return {
    id: String(row.id),
    crop: crop?.name ?? `Crop #${row.crop_id}`,
    cropCode: crop?.code,
    quantityKg: Number(row.quantity),
    harvestDate: row.harvest_date,
    harvestAgeDays: 0,
    freshnessPercent: Number(row.initial_freshness),
    estimatedShelfLifeDays: crop?.typical_shelf_life_days ?? 7,
    spoilageRisk: "Low",
    storage: row.storage_condition ?? "—",
    location: "—",
  }
}

async function loadCropsMap(): Promise<Map<number, Crop>> {
  const crops = await apiRequest<Crop[]>("/api/v1/crops?is_active=true", { auth: true })
  return new Map(crops.map((c) => [c.id, c]))
}

export async function fetchProduceBatches(): Promise<ProduceBatch[]> {
  const [rows, cropsById] = await Promise.all([
    apiRequest<ProduceBatchApi[]>("/api/v1/produce-batches", { auth: true }),
    loadCropsMap(),
  ])
  return rows.map((row) => mapBatch(row, cropsById))
}

export async function fetchProduceById(id: string): Promise<ProduceBatch | undefined> {
  try {
    const [row, cropsById] = await Promise.all([
      apiRequest<ProduceBatchApi>(`/api/v1/produce-batches/${id}`, { auth: true }),
      loadCropsMap(),
    ])
    return mapBatch(row, cropsById)
  } catch {
    return undefined
  }
}

export async function createProduceBatch(payload: CreateProduceBatchPayload): Promise<ProduceBatchApi> {
  return apiRequest<ProduceBatchApi>("/api/v1/produce-batches", {
    method: "POST",
    auth: true,
    body: {
      crop_id: payload.crop_id,
      quantity: payload.quantity,
      unit: "kg",
      harvest_date: new Date(payload.harvest_date).toISOString(),
      initial_freshness: payload.initial_freshness,
      farmer_min_price: payload.farmer_min_price,
      storage_condition: payload.storage_condition ?? null,
    },
  })
}

export async function recommendProduceBatch(batchId: string): Promise<{ recommendationId: number }> {
  const response = await apiRequest<{ recommendation: { id: number } }>(
    `/api/v1/produce-batches/${batchId}/recommend`,
    { method: "POST", auth: true },
  )
  return { recommendationId: response.recommendation.id }
}
