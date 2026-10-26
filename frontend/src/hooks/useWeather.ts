import { useCallback, useEffect, useState } from "react"

import {
  getCurrentWeather,
  isWeatherResponseUsable,
  readWeatherCache,
  WEATHER_CACHE_TTL_MS,
  type WeatherData,
} from "@/services/weather"

type WeatherState = {
  data: WeatherData | null
  loading: boolean
  error: string | null
  retrievedAt: string | null
  status: string
}

export function useWeather(latitude: number | null, longitude: number | null) {
  const [state, setState] = useState<WeatherState>({
    data: null,
    loading: false,
    error: null,
    retrievedAt: null,
    status: "idle",
  })

  const load = useCallback(async (lat: number, lon: number, bypassCache = false) => {
    if (!bypassCache) {
      const cached = readWeatherCache(lat, lon)
      if (cached && isWeatherResponseUsable(cached)) {
        setState({

          data: cached.data,
          loading: false,
          error: null,
          retrievedAt: cached.retrieved_at,
          status: cached.status,
        })
        return
      }
    }

    setState((prev) => ({ ...prev, loading: true, error: null }))
    try {
      const response = await getCurrentWeather(lat, lon, { bypassCache: true })
      if (isWeatherResponseUsable(response)) {
        setState({
          data: response.data,
          loading: false,
          error: null,
          retrievedAt: response.retrieved_at,
          status: response.status,
        })
      } else {
        setState({
          data: null,
          loading: false,
          error: response.error ?? "Weather unavailable",
          retrievedAt: response.retrieved_at,
          status: response.status,
        })
      }
    } catch (err) {
      setState({
        data: null,
        loading: false,
        error: err instanceof Error ? err.message : "Failed to load weather",
        retrievedAt: null,
        status: "error",
      })
    }
  }, [])

  useEffect(() => {
    if (latitude === null || longitude === null) return

    void load(latitude, longitude)
    const interval = setInterval(
      () => void load(latitude, longitude, true),
      WEATHER_CACHE_TTL_MS,
    )
    return () => clearInterval(interval)
  }, [latitude, longitude, load])

  return {
    ...state,
    refresh: () =>
      latitude !== null && longitude !== null && load(latitude, longitude, true),
  }
}

export function useGeolocation() {
  const [coords, setCoords] = useState<{ lat: number; lon: number } | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!navigator.geolocation) {
      setError("Geolocation not supported")
      return
    }
    navigator.geolocation.getCurrentPosition(
      (position) => {
        setCoords({
          lat: position.coords.latitude,
          lon: position.coords.longitude,
        })
      },
      (err) => {
        setError(err.message)
      },
      { timeout: 10000, maximumAge: 300000 },
    )
  }, [])

  return { coords, error }
}
