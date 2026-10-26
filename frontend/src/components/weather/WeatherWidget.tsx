import { ArrowUpRight, Cloud, CloudRain, CloudSun, Sun } from "lucide-react"

import { Skeleton } from "@/components/ui/skeleton"
import { useGeolocation, useWeather } from "@/hooks/useWeather"

const cardClass =
  "flex w-[280px] max-w-full shrink-0 min-h-[300px] flex-col rounded-3xl bg-gradient-to-b from-slate-800 to-slate-950 p-5 text-white shadow-lg"

function WeatherIcon({ condition }: { condition: string }) {
  const main = condition.toLowerCase()
  if (main.includes("rain") || main.includes("drizzle")) {
    return <CloudRain className="size-7 shrink-0 text-white/90" />
  }
  if (main.includes("cloud")) {
    return <Cloud className="size-7 shrink-0 text-white/90" />
  }
  if (main.includes("clear") || main.includes("sun")) {
    return <Sun className="size-7 shrink-0 text-white/90" />
  }
  return <CloudSun className="size-7 shrink-0 text-white/90" />
}

type WeatherWidgetProps = {
  fallbackLatitude?: number | null
  fallbackLongitude?: number | null
}

export function WeatherWidget({
  fallbackLatitude = null,
  fallbackLongitude = null,
}: WeatherWidgetProps) {
  const { coords } = useGeolocation()
  const lat = coords?.lat ?? fallbackLatitude
  const lon = coords?.lon ?? fallbackLongitude
  const { data, loading, error, retrievedAt } = useWeather(lat, lon)

  if (loading && !data) {
    return (
      <div className={`${cardClass} justify-between gap-4`}>
        <Skeleton className="h-4 w-24 bg-white/20" />
        <Skeleton className="h-14 w-20 bg-white/20" />
        <Skeleton className="h-4 w-full bg-white/20" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className={`${cardClass} justify-center`}>
        <p className="text-sm font-medium">Weather</p>
        <p className="mt-2 text-xs text-white/60">{error ?? "Unavailable"}</p>
      </div>
    )
  }

  const updatedLabel = retrievedAt
    ? `Updated ${new Date(retrievedAt).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`
    : null

  return (
    <div className={cardClass} role="region" aria-label="Current weather">
      <div className="flex items-center justify-between gap-2">
        <span className="truncate text-sm font-medium tracking-wide">{data.location_name}</span>
        <ArrowUpRight className="size-4 shrink-0 text-white/70" />
      </div>

      <p className="mt-2 text-5xl font-light leading-none tracking-tight sm:text-6xl">
        {Math.round(data.temperature_c)}°
      </p>

      <div className="mt-auto flex flex-col gap-3 pt-4">
        <div className="flex items-start gap-2">
          <WeatherIcon condition={data.condition_main || data.condition} />
          <p className="min-w-0 text-sm leading-snug text-white/80">{data.condition}</p>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1 text-sm text-white/70">
          <div className="flex gap-3">
            <span>H:{Math.round(data.high_c)}°</span>
            <span>L:{Math.round(data.low_c)}°</span>
          </div>
          {updatedLabel ? (
            <span className="text-[10px] text-white/40">{updatedLabel}</span>
          ) : null}
        </div>
      </div>
    </div>
  )
}
