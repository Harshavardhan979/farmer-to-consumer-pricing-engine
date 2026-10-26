/* eslint-disable react-refresh/only-export-components */
import {
  createContext,
  useCallback,
  useContext,
  useMemo,
  useState,
  type ReactNode,
} from "react"

import {
  getMockSession,
  loginWithApi,
  mockLogout,
  mockSaveProfile,
  signupWithApi,
  type AuthUser,
} from "@/services/auth"

type AuthContextValue = {
  user: AuthUser | null
  isAuthenticated: boolean
  login: (mobile: string, password: string) => Promise<void>
  signup: (name: string, mobile: string, password: string) => Promise<void>
  logout: () => void
  saveProfile: (user: AuthUser) => void
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(() => getMockSession())

  const login = useCallback(async (mobile: string, password: string) => {
    const nextUser = await loginWithApi(mobile, password)
    setUser(nextUser)
  }, [])

  const signup = useCallback(async (name: string, mobile: string, password: string) => {
    const nextUser = await signupWithApi(name, mobile, password)
    setUser(nextUser)
  }, [])

  const logout = useCallback(() => {
    mockLogout()
    setUser(null)
  }, [])

  const saveProfile = useCallback((nextUser: AuthUser) => {
    setUser(mockSaveProfile(nextUser))
  }, [])

  const value = useMemo(
    () => ({
      user,
      isAuthenticated: Boolean(user),
      login,
      signup,
      logout,
      saveProfile,
    }),
    [user, login, signup, logout, saveProfile]
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error("useAuth must be used within AuthProvider")
  }
  return context
}
