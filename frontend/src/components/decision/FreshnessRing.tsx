import { normalizeFreshnessPercent } from "@/lib/freshness"

type FreshnessRingProps = {
  score: number
  label?: string
}

export function FreshnessRing({ score, label = "Freshness" }: FreshnessRingProps) {
  const radius = 54
  const circumference = 2 * Math.PI * radius
  const displayScore = normalizeFreshnessPercent(score)
  const progress = displayScore
  const offset = circumference - (progress / 100) * circumference
  const scoreText =
    displayScore % 1 === 0 ? String(Math.round(displayScore)) : displayScore.toFixed(1)

  return (
    <div className="flex flex-col items-center gap-2">
      <div className="relative size-32">
        <svg className="size-full -rotate-90" viewBox="0 0 128 128">
          <circle
            cx="64"
            cy="64"
            r={radius}
            fill="none"
            stroke="currentColor"
            strokeWidth="10"
            className="text-muted/30"
          />
          <circle
            cx="64"
            cy="64"
            r={radius}
            fill="none"
            stroke="currentColor"
            strokeWidth="10"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            className="text-primary transition-all duration-500"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-2xl font-semibold tabular-nums">{scoreText}</span>
          <span className="text-xs text-muted-foreground">/ 100</span>
        </div>
      </div>
      <p className="text-sm font-medium">{label}</p>
    </div>
  )
}
