import {
  History,
  LayoutDashboard,
  MapPin,
  Sprout,
  UserRound,
  WandSparkles,
  type LucideIcon,
} from "lucide-react"

export type NavItem = {
  label: string
  to: string
  icon: LucideIcon
}

export const APP_NAV_ITEMS: NavItem[] = [
  { label: "AgriPrice AI", to: "/dashboard", icon: LayoutDashboard },
  { label: "Analyze Produce", to: "/analyze", icon: WandSparkles },
  { label: "Markets", to: "/markets", icon: MapPin },
  { label: "My Produce", to: "/produce", icon: Sprout },
  { label: "History", to: "/history", icon: History },
  { label: "Profile", to: "/profile", icon: UserRound },
]
