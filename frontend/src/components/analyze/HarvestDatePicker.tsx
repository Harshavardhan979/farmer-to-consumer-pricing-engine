import { format } from "date-fns"
import { CalendarIcon } from "lucide-react"

import { Button } from "@/components/ui/button"
import { Calendar } from "@/components/ui/calendar"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"

export function HarvestDatePicker({
  date,
  onChange,
}: {
  date: Date | undefined
  onChange: (date: Date | undefined) => void
}) {
  return (
    <Popover>
      <PopoverTrigger
        className="w-full"
        render={
          <Button variant="outline" className="w-full justify-start font-normal" />
        }
      >
        <CalendarIcon />
        {date ? format(date, "dd MMM yyyy") : "Select harvest date"}
      </PopoverTrigger>
      <PopoverContent align="start" className="w-auto p-0">
        <Calendar
          mode="single"
          selected={date}
          onSelect={onChange}
          disabled={{ after: new Date() }}
        />
      </PopoverContent>
    </Popover>
  )
}
