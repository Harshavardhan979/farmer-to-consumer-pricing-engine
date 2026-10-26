import { cn } from "@/lib/utils"

export function AiDisclaimer({ className }: { className?: string }) {
  return (
    <p
      className={cn(
        "text-center text-[12px] leading-snug text-muted-foreground",
        className,
      )}
    >
      This is all ai generated, it can make mistakes, please check for important
      info.
    </p>
  )
}
