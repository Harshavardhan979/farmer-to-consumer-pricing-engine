import { useMemo, useState, type FormEvent } from "react"
import { Check, MapPin, Phone, Store } from "lucide-react"
import { z } from "zod"

import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import {
  Field,
  FieldError,
  FieldGroup,
  FieldLabel,
} from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { DEMO_LOCATIONS, DEMO_NEARBY_MARKETS } from "@/data/demo"
import { useAuth } from "@/hooks/useAuth"

const profileSchema = z.object({
  name: z.string().trim().min(2, "Enter your name"),
  mobile: z
    .string()
    .trim()
    .regex(/^[6-9]\d{9}$/, "Enter a valid 10-digit mobile number"),
  location: z.string().min(1, "Select a location"),
  preferredMarket: z.string().min(1, "Select a preferred market"),
})

function titleCase(value: string) {
  return value
    .split(/[\s_-]+/)
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ")
}

export function ProfilePage() {
  const { user, saveProfile } = useAuth()
  const [name, setName] = useState(user?.name ?? "")
  const [mobile, setMobile] = useState(user?.mobile ?? "")
  const [location, setLocation] = useState(user?.location ?? DEMO_LOCATIONS[0]?.value ?? "")
  const [preferredMarket, setPreferredMarket] = useState(
    user?.preferredMarket ?? DEMO_NEARBY_MARKETS[0]?.name ?? ""
  )
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [saved, setSaved] = useState(false)

  const locationOptions = useMemo(() => {
    const options = [...DEMO_LOCATIONS]
    if (location && !options.some((option) => option.value === location)) {
      options.push({ value: location, label: titleCase(location) })
    }
    return options
  }, [location])

  const marketOptions = useMemo(() => {
    const names = DEMO_NEARBY_MARKETS.map((market) => market.name)
    if (preferredMarket && !names.includes(preferredMarket)) {
      return [...names, preferredMarket]
    }
    return names
  }, [preferredMarket])

  const locationLabel =
    locationOptions.find((option) => option.value === location)?.label ?? titleCase(location)
  const initials = (name || "F")
    .split(" ")
    .map((part) => part[0])
    .join("")
    .slice(0, 2)
    .toUpperCase()
  const isDirty =
    name !== (user?.name ?? "") ||
    mobile !== (user?.mobile ?? "") ||
    location !== (user?.location ?? "") ||
    preferredMarket !== (user?.preferredMarket ?? "")

  function markDirty() {
    setSaved(false)
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault()
    const result = profileSchema.safeParse({ name, mobile, location, preferredMarket })
    if (!result.success) {
      const nextErrors: Record<string, string> = {}
      for (const issue of result.error.issues) {
        const key = String(issue.path[0])
        if (!nextErrors[key]) nextErrors[key] = issue.message
      }
      setErrors(nextErrors)
      setSaved(false)
      return
    }

    setErrors({})
    saveProfile(result.data)
    setSaved(true)
  }

  return (
    <div className="mx-auto w-full max-w-5xl space-y-6">
      <p className="text-sm text-muted-foreground">
        Manage how AgriPrice AI addresses you and which market to prefer by default. Changes are
        saved on this device for now.
      </p>

      <div className="grid items-start gap-6 lg:grid-cols-[minmax(16rem,19rem)_minmax(0,1fr)]">
        <Card>
          <CardContent className="flex flex-col items-center gap-4 pt-2 text-center sm:items-start sm:text-left lg:items-center lg:text-center">
            <Avatar className="size-16">
              <AvatarFallback className="text-base">{initials || "F"}</AvatarFallback>
            </Avatar>
            <div className="min-w-0 w-full space-y-1">
              <p className="truncate font-heading text-lg font-medium">{name || "Farmer"}</p>
              <p className="flex items-center justify-center gap-1.5 text-sm text-muted-foreground sm:justify-start lg:justify-center">
                <Phone className="size-3.5 shrink-0" />
                <span className="truncate">{mobile || "No mobile number"}</span>
              </p>
            </div>
            <dl className="grid w-full gap-3 border-t pt-4 text-left">
              <div className="flex items-start gap-2">
                <MapPin className="mt-0.5 size-4 shrink-0 text-muted-foreground" />
                <div className="min-w-0">
                  <dt className="text-xs text-muted-foreground">Location</dt>
                  <dd className="truncate text-sm font-medium">{locationLabel || "Not set"}</dd>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <Store className="mt-0.5 size-4 shrink-0 text-muted-foreground" />
                <div className="min-w-0">
                  <dt className="text-xs text-muted-foreground">Preferred market</dt>
                  <dd className="truncate text-sm font-medium">{preferredMarket || "Not set"}</dd>
                </div>
              </div>
            </dl>
          </CardContent>
        </Card>

        <Card>
          <form onSubmit={onSubmit} className="flex flex-col">
            <CardHeader className="border-b pb-4">
              <CardTitle>Account details</CardTitle>
              <CardDescription>
                These details are used across recommendations and market defaults.
              </CardDescription>
            </CardHeader>
            <CardContent className="py-6">
              <FieldGroup className="grid gap-4 sm:grid-cols-2">
                <Field data-invalid={Boolean(errors.name) || undefined}>
                  <FieldLabel htmlFor="name">Name</FieldLabel>
                  <Input
                    id="name"
                    value={name}
                    autoComplete="name"
                    onChange={(event) => {
                      markDirty()
                      setName(event.target.value)
                    }}
                  />
                  <FieldError>{errors.name}</FieldError>
                </Field>
                <Field data-invalid={Boolean(errors.mobile) || undefined}>
                  <FieldLabel htmlFor="mobile">Mobile number</FieldLabel>
                  <Input
                    id="mobile"
                    inputMode="numeric"
                    autoComplete="tel"
                    value={mobile}
                    onChange={(event) => {
                      markDirty()
                      setMobile(event.target.value)
                    }}
                  />
                  <FieldError>{errors.mobile}</FieldError>
                </Field>
                <Field data-invalid={Boolean(errors.location) || undefined}>
                  <FieldLabel>Location</FieldLabel>
                  <Select
                    value={location}
                    onValueChange={(value) => {
                      if (!value) return
                      markDirty()
                      setLocation(String(value))
                    }}
                  >
                    <SelectTrigger className="w-full min-w-0">
                      <SelectValue placeholder="Select location">
                        {locationLabel}
                      </SelectValue>
                    </SelectTrigger>
                    <SelectContent align="start" alignItemWithTrigger={false}>
                      {locationOptions.map((option) => (
                        <SelectItem key={option.value} value={option.value}>
                          {option.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FieldError>{errors.location}</FieldError>
                </Field>
                <Field data-invalid={Boolean(errors.preferredMarket) || undefined}>
                  <FieldLabel>Preferred market</FieldLabel>
                  <Select
                    value={preferredMarket}
                    onValueChange={(value) => {
                      if (!value) return
                      markDirty()
                      setPreferredMarket(String(value))
                    }}
                  >
                    <SelectTrigger className="w-full min-w-0">
                      <SelectValue placeholder="Select market">{preferredMarket}</SelectValue>
                    </SelectTrigger>
                    <SelectContent align="start" alignItemWithTrigger={false}>
                      {marketOptions.map((market) => (
                        <SelectItem key={market} value={market}>
                          {market}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FieldError>{errors.preferredMarket}</FieldError>
                </Field>
              </FieldGroup>
            </CardContent>
            <CardFooter className="justify-between gap-3">
              <p className="min-h-5 text-sm text-muted-foreground">
                {saved ? (
                  <span className="inline-flex items-center gap-1.5 text-foreground">
                    <Check className="size-3.5" />
                    Changes saved locally.
                  </span>
                ) : null}
              </p>
              <Button type="submit" disabled={!isDirty}>
                Save changes
              </Button>
            </CardFooter>
          </form>
        </Card>
      </div>
    </div>
  )
}
