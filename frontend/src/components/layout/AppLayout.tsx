import { Outlet, useLocation } from "react-router-dom"

import { AiDisclaimer } from "@/components/layout/AiDisclaimer"
import { AppHeader } from "@/components/layout/AppHeader"
import { AppSidebar } from "@/components/layout/AppSidebar"
import { SidebarInset, SidebarProvider } from "@/components/ui/sidebar"

const PAGE_TITLES: Record<string, string> = {
  "/dashboard": "AgriPrice AI",
  "/analyze": "Analyze Produce",
  "/markets": "Market Insights",
  "/produce": "My Produce",
  "/history": "Recommendation History",
  "/profile": "Profile",
}

function pageTitle(pathname: string) {
  if (pathname.startsWith("/recommendation/")) return "AI Recommendation"
  if (pathname.startsWith("/produce/") && pathname !== "/produce") {
    return "Produce Details"
  }
  return PAGE_TITLES[pathname] ?? "AgriPrice AI"
}

export function AppLayout() {
  const location = useLocation()

  return (
    <SidebarProvider>
      <AppSidebar />
      <SidebarInset>
        <AppHeader title={pageTitle(location.pathname)} />
        <div className="flex flex-1 flex-col overflow-auto p-4 md:p-8">
          <Outlet />
          <AiDisclaimer className="mt-8 shrink-0 pb-2" />
        </div>
      </SidebarInset>
    </SidebarProvider>
  )
}
