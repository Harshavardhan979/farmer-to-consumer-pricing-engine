import { CropThumbnail } from "@/components/crops/CropThumbnail"
import { cropNameToCode } from "@/data/cropCatalog"
import { cn } from "@/lib/utils"

type CropLabelProps = {
  name: string
  code?: string
  variety?: string
  size?: "sm" | "md" | "lg"
  className?: string
  titleClassName?: string
}

const THUMB_SIZE: Record<NonNullable<CropLabelProps["size"]>, string> = {
  sm: "size-7",
  md: "size-8",
  lg: "size-10",
}

export function CropLabel({
  name,
  code,
  variety,
  size = "sm",
  className,
  titleClassName,
}: CropLabelProps) {
  const resolvedCode = code ?? cropNameToCode(name)
  const label = variety ? `${name} (${variety})` : name

  return (
    <span className={cn("inline-flex min-w-0 items-center gap-2", className)}>
      <CropThumbnail code={resolvedCode} name={name} className={THUMB_SIZE[size]} />
      <span className={cn("truncate font-medium", titleClassName)}>{label}</span>
    </span>
  )
}
