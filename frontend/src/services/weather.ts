import { apiRequest } from "@/lib/api"

const WEATHER_CACHE_PREFIX = "agriprice:weather:"
/** Keep cached weather for 18 minutes (within the 15–20 min window). */
export const WEATHER_CACHE_TTL_MS = 18 * 60 * 1000

export type WeatherData = {
  location_name: string
  latitude: number
  longitude: number
  temperature_c: number
  feels_like_c: number
  humidity_pct: number
  wind_speed_mps: number
  cloud_cover_pct: number
  condition: string
  condition_main: string
  high_c: number
  low_c: number
  rainfall_mm: number
}

export function isWeatherResponseUsable(
  response: WeatherResponse | null | undefined,
): boolean {
  return Boolean(
    response?.data && (response.status === "ok" || response.status === "stale"),
  )
}

export type WeatherResponse = {
  source: string
  retrieved_at: string
  data_timestamp: string | null
  status: string
  data: WeatherData | null
  error?: string
  warnings?: string[]
}

type WeatherCacheRecord = {
  cachedAt: number
  response: WeatherResponse
}

function weatherCacheKey(latitude: number, longitude: number): string {
  return `${WEATHER_CACHE_PREFIX}${latitude.toFixed(4)}:${longitude.toFixed(4)}`
}

export function readWeatherCache(
  latitude: number,
  longitude: number,
): WeatherResponse | null {
  try {
    const raw = localStorage.getItem(weatherCacheKey(latitude, longitude))
    if (!raw) {
      return null
    }
    const record = JSON.parse(raw) as WeatherCacheRecord
    if (Date.now() - record.cachedAt > WEATHER_CACHE_TTL_MS) {
      localStorage.removeItem(weatherCacheKey(latitude, longitude))
      return null
    }
    return record.response
  } catch {
    return null
  }
}

export function writeWeatherCache(
  latitude: number,
  longitude: number,
  response: WeatherResponse,
): void {
  if (!isWeatherResponseUsable(response)) {
    return
  }
  try {
    const record: WeatherCacheRecord = {
      cachedAt: Date.now(),
      response,
    }
    localStorage.setItem(weatherCacheKey(latitude, longitude), JSON.stringify(record))
  } catch {
    /* ignore quota / private mode */
  }
}

export async function fetchCurrentWeather(
  latitude: number,
  longitude: number,
): Promise<WeatherResponse> {
  return apiRequest<WeatherResponse>(
    `/api/v1/weather/current?latitude=${latitude}&longitude=${longitude}`,
  )
}

export async function getCurrentWeather(
  latitude: number,
  longitude: number,
  options?: { bypassCache?: boolean },
): Promise<WeatherResponse> {
  if (!options?.bypassCache) {
    const cached = readWeatherCache(latitude, longitude)
    if (cached) {
      return cached
    }
  }

  const response = await fetchCurrentWeather(latitude, longitude)
  writeWeatherCache(latitude, longitude, response)
  return response
}
