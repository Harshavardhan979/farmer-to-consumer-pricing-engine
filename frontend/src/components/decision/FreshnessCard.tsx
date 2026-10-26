import { useRef, useState, type ChangeEvent } from "react"

import { FreshnessRing } from "@/components/decision/FreshnessRing"
import { ModelStateWrapper } from "@/components/decision/ModelStateWrapper"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import type { FreshnessResult } from "@/types/decision"

type FreshnessCardProps = {
  freshness: FreshnessResult
  loading?: boolean
}

export function FreshnessCard({ freshness, loading }: FreshnessCardProps) {
  const status = loading ? "loading" : freshness.status

  return (
    <ModelStateWrapper
      title="Freshness Assessment"
      description="Crop condition signal (Model 3)"
      status={status}
      loadingMessage="Assessing crop condition..."
      errorMessage={freshness.errorMessage}
      emptyMessage="Upload a crop image below or run a full recommendation."
    >
      <div className="flex flex-col items-center gap-4 sm:flex-row sm:items-start">
        <FreshnessRing score={freshness.score} label={freshness.label} />
        <div className="min-w-0 space-y-2 text-center sm:text-left">
          {freshness.status === "success" ? (
            <Badge variant="outline">Live model result</Badge>
          ) : null}
          <p className="text-sm">{freshness.assessment}</p>
          <p className="text-xs text-muted-foreground">
            Freshness affects the recommended selling window.
          </p>
        </div>
      </div>
    </ModelStateWrapper>
  )
}

type FreshnessUploadProps = {
  onAnalyze: (file: File) => Promise<unknown>
  isAnalyzing?: boolean
}

export function FreshnessUpload({ onAnalyze, isAnalyzing = false }: FreshnessUploadProps) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    if (!file) return
    setSelectedFile(file)
    setPreview(URL.createObjectURL(file))
  }

  async function handleAnalyze() {
    if (!selectedFile) return
    await onAnalyze(selectedFile)
  }

  return (
    <Card className="min-w-0">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between gap-2">
          <CardTitle className="text-base">Freshness image upload</CardTitle>
          <Badge variant="secondary">Model 3</Badge>
        </div>
        <CardDescription>Optional — analyze crop quality from a photo</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <input
          ref={inputRef}
          type="file"
          accept="image/jpeg,image/png,image/webp"
          className="hidden"
          onChange={handleFileChange}
        />
        {preview ? (
          <img
            src={preview}
            alt="Crop preview"
            className="max-h-48 w-full rounded-lg object-contain bg-muted/30"
          />
        ) : (
          <button
            type="button"
            onClick={() => inputRef.current?.click()}
            className="flex min-h-[120px] w-full flex-col items-center justify-center rounded-lg border border-dashed bg-muted/20 px-4 py-6 text-center text-sm text-muted-foreground transition-colors hover:bg-muted/40"
          >
            Tap to select a crop image
          </button>
        )}
        <div className="flex flex-wrap gap-2">
          <Button type="button" variant="outline" onClick={() => inputRef.current?.click()}>
            Choose image
          </Button>
          <Button type="button" onClick={handleAnalyze} disabled={!selectedFile || isAnalyzing}>
            {isAnalyzing ? "Analyzing…" : "Analyze freshness"}
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}
