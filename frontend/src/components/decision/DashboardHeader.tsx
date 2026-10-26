import type { ReactNode } from "react"

import { CropLabel } from "@/components/crops/CropLabel"
import { formatQuantity } from "@/lib/format"
import type { AnalysisResult } from "@/types/decision"

type DashboardHeaderProps = {
  result: AnalysisResult
}

export function DashboardHeader({ result }: DashboardHeaderProps) {
  const { input, freshness } = result

  return (
    <section className="space-y-3">
      <div className="flex flex-wrap items-center gap-2">
        <h2 className="font-heading text-2xl font-medium">Today&apos;s Crop Decision</h2>
      </div>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <InfoItem label="Crop">
          <CropLabel name={input.crop} variety={input.variety} titleClassName="text-sm font-medium" />
        </InfoItem>
        <InfoItem label="Location" value={input.location} />
        <InfoItem label="Quantity" value={formatQuantity(input.quantityKg)} />
        <InfoItem label="Harvest date" value={input.harvestDate} />
        <InfoItem label="Freshness" value={freshness.label} />
        <InfoItem label="Storage" value={input.storage} />
        <InfoItem label="Transport" value={input.transport} />
      </div>
    </section>
  )
}

function InfoItem({
  label,
  value,
  children,
}: {
  label: string
  value?: string
  children?: ReactNode
}) {
  return (
    <div className="rounded-lg border bg-card px-4 py-3">
      <p className="text-xs text-muted-foreground">{label}</p>
      <div className="mt-1 text-sm font-medium">{children ?? value}</div>
    </div>
  )
}
