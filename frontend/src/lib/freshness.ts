/**
 * Model 3 returns confidence as a 0–1 probability. UI scores are 0–100.
 */
export function normalizeFreshnessPercent(value: number): number {
  if (!Number.isFinite(value)) {
    return 0
  }

  let percent = value

  if (percent > 0 && percent <= 1) {
    percent *= 100
  } else if (percent > 100 && percent <= 10_000) {
    // Already scaled once (e.g. 60.3 stored as score then multiplied again → 6030)
    while (percent > 100 && percent <= 10_000) {
      percent /= 100
    }
  } else if (percent > 10_000) {
    return 100
  }

  return Math.round(Math.min(100, Math.max(0, percent)) * 10) / 10
}

export function formatFreshnessLabel(raw: string): string {
  const cleaned = raw
    .replace(/_/g, " ")
    .replace(/\s+/g, " ")
    .trim()
  if (!cleaned) {
    return "Unknown"
  }
  return cleaned.replace(/\b\w/g, (char) => char.toUpperCase())
}
