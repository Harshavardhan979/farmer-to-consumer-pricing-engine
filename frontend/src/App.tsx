import { Navigate, Route, Routes } from "react-router-dom"

import { ProtectedRoute, PublicOnlyRoute } from "@/components/layout/ProtectedRoute"
import { AnalyzePage } from "@/pages/AnalyzePage"
import { DashboardPage } from "@/pages/DashboardPage"
import { HistoryPage } from "@/pages/HistoryPage"
import { LandingPage } from "@/pages/LandingPage"
import { LoginPage } from "@/pages/LoginPage"
import { MarketsPage } from "@/pages/MarketsPage"
import { ProduceDetailsPage } from "@/pages/ProduceDetailsPage"
import { ProducePage } from "@/pages/ProducePage"
import { ProfilePage } from "@/pages/ProfilePage"
import { RecommendationPage } from "@/pages/RecommendationPage"
import { SignupPage } from "@/pages/SignupPage"

export function App() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route element={<PublicOnlyRoute />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/signup" element={<SignupPage />} />
      </Route>
      <Route element={<ProtectedRoute />}>
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/analyze" element={<AnalyzePage />} />
        <Route path="/recommendation/:id" element={<RecommendationPage />} />
        <Route path="/markets" element={<MarketsPage />} />
        <Route path="/produce" element={<ProducePage />} />
        <Route path="/produce/:id" element={<ProduceDetailsPage />} />
        <Route path="/history" element={<HistoryPage />} />
        <Route path="/profile" element={<ProfilePage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default App
