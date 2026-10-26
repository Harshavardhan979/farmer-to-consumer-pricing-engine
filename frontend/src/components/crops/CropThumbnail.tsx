import { useState } from "react"

import { getCropImagePath } from "@/data/cropCatalog"
import { cn } from "@/lib/utils"

type CropThumbnailProps = {
  code: string
  name: string
  className?: string
}

export function CropThumbnail({ code, name, className }: CropThumbnailProps) {
  const [failed, setFailed] = useState(false)
  const src = getCropImagePath(code)

  if (failed) {
    return (
      <span
        className={cn(
          "inline-flex shrink-0 items-center justify-center rounded-md bg-muted text-xs font-medium text-muted-foreground",
          className,
        )}
        aria-hidden
      >
        {name.charAt(0)}
      </span>
    )
  }

  return (
    <img
      src={src}
      alt=""
      className={cn("size-7 shrink-0 rounded-md object-cover", className)}
      onError={() => setFailed(true)}
    />
  )
}
