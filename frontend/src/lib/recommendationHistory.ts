import type { HistoryRow } from "@/data/demo"
import type { AnalysisResult } from "@/types/decision"

const STORAGE_KEY = "agriprice:recommendationHistory"
const ANALYSIS_PREFIX = "agriprice:analysis:"

export type SavedRecommendation = HistoryRow & {
  source: "dashboard"
  requestId: string
}

export function loadLocalRecommendationHistory(): SavedRecommendation[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return []
    return JSON.parse(raw) as SavedRecommendation[]
  } catch {
    return []
  }
}

export function saveLocalRecommendation(entry: SavedRecommendation): void {
  const existing = loadLocalRecommendationHistory()
  const next = [entry, ...existing.filter((row) => row.id !== entry.id)].slice(0, 50)
  localStorage.setItem(STORAGE_KEY, JSON.stringify(next))
}

export function saveLocalAnalysisSnapshot(requestId: string, analysis: AnalysisResult): void {
  try {
    localStorage.setItem(`${ANALYSIS_PREFIX}${requestId}`, JSON.stringify(analysis))
  } catch {
    /* ignore quota errors */
  }
}

export function loadLocalAnalysisSnapshot(requestId: string): AnalysisResult | null {
  try {
    const raw = localStorage.getItem(`${ANALYSIS_PREFIX}${requestId}`)
    if (!raw) return null
    return JSON.parse(raw) as AnalysisResult
  } catch {
    return null
  }
}

export function mergeHistoryRows(
  apiRows: HistoryRow[],
  localRows: SavedRecommendation[],
): HistoryRow[] {
  const byId = new Map<string, HistoryRow>()
  for (const row of apiRows) {
    byId.set(`batch-${row.id}`, row)
  }
  for (const row of localRows) {
    byId.set(`local-${row.id}`, { ...row, id: `local-${row.id}` })
  }
  return Array.from(byId.values()).sort(
    (a, b) => new Date(b.date).getTime() - new Date(a.date).getTime(),
  )
}
