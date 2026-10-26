import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import type { SellingWindow } from "@/types/decision"

type SellingWindowCardProps = {
  sellingWindow: SellingWindow
}

export function SellingWindowCard({ sellingWindow }: SellingWindowCardProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Recommended Selling Window</CardTitle>
        <CardDescription>{sellingWindow.recommendedLabel}</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {sellingWindow.timeline.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            Run a recommendation to see the suggested selling window.
          </p>
        ) : null}
        <div className="space-y-4">
          {sellingWindow.timeline.map((step, index) => (
            <div key={step.label} className="flex gap-4">
              <div className="flex flex-col items-center">
                <div className="size-3 rounded-full bg-primary" />
                {index < sellingWindow.timeline.length - 1 ? (
                  <div className="my-1 h-10 w-px bg-border" />
                ) : null}
              </div>
              <div className="pb-2">
                <p className="font-medium">{step.label}</p>
                <p className="text-sm text-muted-foreground">{step.description}</p>
              </div>
            </div>
          ))}
        </div>
        {sellingWindow.reason ? (
          <p className="rounded-lg border bg-muted/30 px-4 py-3 text-sm">{sellingWindow.reason}</p>
        ) : null}
      </CardContent>
    </Card>
  )
}
