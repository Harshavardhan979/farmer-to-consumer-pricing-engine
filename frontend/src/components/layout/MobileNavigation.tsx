import { Link } from "react-router-dom"
import { Leaf, LogOut, Menu } from "lucide-react"

import { APP_NAV_ITEMS } from "@/components/layout/nav"
import { Button } from "@/components/ui/button"
import {
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet"
import { useAuth } from "@/hooks/useAuth"

export function MobileNavigation() {
  const { logout } = useAuth()

  return (
    <Sheet>
      <SheetTrigger
        className="md:hidden"
        render={<Button variant="outline" size="icon" />}
      >
        <Menu />
        <span className="sr-only">Open navigation</span>
      </SheetTrigger>
      <SheetContent side="left" className="flex h-full w-72 flex-col p-0">
        <SheetHeader className="border-b px-4 py-4 text-left">
          <SheetTitle className="flex items-center gap-2">
            <span className="flex size-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
              <Leaf className="size-4" />
            </span>
            AgriPrice AI
          </SheetTitle>
        </SheetHeader>
        <nav className="flex flex-1 flex-col gap-1 p-3">
          {APP_NAV_ITEMS.map((item) => (
            <Button
              key={item.to}
              variant="ghost"
              className="justify-start"
              render={<Link to={item.to} />}
            >
              <item.icon />
              {item.label}
            </Button>
          ))}
        </nav>
        <div className="border-t p-3">
          <Button variant="ghost" className="w-full justify-start" onClick={logout}>
            <LogOut />
            Logout
          </Button>
        </div>
      </SheetContent>
    </Sheet>
  )
}
