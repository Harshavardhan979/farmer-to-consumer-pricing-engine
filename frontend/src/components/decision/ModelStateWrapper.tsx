import type { ReactNode } from "react"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import type { ModelStatus } from "@/types/decision"

type ModelStateWrapperProps = {
  title: string
  description?: string
  status: ModelStatus
  loadingMessage?: string
  errorMessage?: string
  emptyMessage?: string
  children: ReactNode
}

export function ModelStateWrapper({
  title,
  description,
  status,
  loadingMessage = "Loading...",
  errorMessage,
  emptyMessage = "No data available",
  children,
}: ModelStateWrapperProps) {
  return (
    <Card className="min-w-0">
      <CardHeader>
        <CardTitle>{title}</CardTitle>
        {description ? <CardDescription>{description}</CardDescription> : null}
      </CardHeader>
      <CardContent>
        {status === "loading" ? (
          <div className="space-y-3">
            <p className="text-sm text-muted-foreground">{loadingMessage}</p>
            <Skeleton className="h-24 w-full" />
          </div>
        ) : null}
        {status === "error" ? (
          <p className="text-sm text-destructive">{errorMessage ?? "Prediction unavailable"}</p>
        ) : null}
        {status === "unavailable" ? (
          <p className="rounded-lg border border-amber-200/80 bg-amber-50 px-3 py-2 text-sm text-amber-950 dark:border-amber-900/50 dark:bg-amber-950/30 dark:text-amber-100">
            {errorMessage ?? emptyMessage}
          </p>
        ) : null}
        {status === "idle" ? (
          <p className="text-sm text-muted-foreground">{emptyMessage}</p>
        ) : null}
        {status === "success" ? children : null}
      </CardContent>
    </Card>
  )
}
