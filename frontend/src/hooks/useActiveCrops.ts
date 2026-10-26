import { useEffect, useState } from "react"

import { getActiveCrops } from "@/services/crops"
import type { Crop } from "@/types/api"

export function useActiveCrops() {
  const [crops, setCrops] = useState<Crop[]>([])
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
        if (!cancelled) {
          setCrops([])
          setError(err.message)
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [])

  return { crops, loading, error }
}
