import { Link } from "react-router-dom"
import { Leaf } from "lucide-react"

import { Button } from "@/components/ui/button"

export function PublicHeader() {
  return (
    <header className="border-b bg-background">
      <div className="mx-auto flex h-14 max-w-5xl items-center justify-between px-4">
        <Link to="/" className="flex items-center gap-2">
          <span className="flex size-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
            <Leaf className="size-4" />
          </span>
          <span className="font-heading font-medium">AgriPrice AI</span>
        </Link>
        <div className="flex items-center gap-2">
          <Button variant="ghost" size="sm" render={<Link to="/login" />}>
            Login
          </Button>
          <Button size="sm" render={<Link to="/signup" />}>
            Get Started
          </Button>
        </div>
      </div>
    </header>
  )
}
