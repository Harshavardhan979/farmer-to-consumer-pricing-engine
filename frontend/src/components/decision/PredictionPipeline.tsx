import { Check, Circle, Loader2 } from "lucide-react"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import type { PipelineStage } from "@/types/decision"

type PredictionPipelineProps = {
  stages: PipelineStage[]
  message?: string
  visible?: boolean
}

export function PredictionPipeline({ stages, message, visible = true }: PredictionPipelineProps) {
  if (!visible) return null

  return (
    <Card>
      <CardHeader>
        <CardTitle>AI Processing Status</CardTitle>
        <CardDescription>{message || "Running inference pipeline..."}</CardDescription>
      </CardHeader>
      <CardContent className="space-y-3">
        {stages.map((stage) => (
          <div key={stage.id} className="flex items-center gap-3 text-sm">
            <StageIcon status={stage.status} />
            <span className={stage.status === "active" ? "font-medium" : "text-muted-foreground"}>
              {stage.label}
            </span>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}

function StageIcon({ status }: { status: PipelineStage["status"] }) {
  if (status === "complete") {
    return <Check className="size-4 text-primary" />
  }
  if (status === "active") {
    return <Loader2 className="size-4 animate-spin text-primary" />
  }
  return <Circle className="size-4 text-muted-foreground/50" />
}
