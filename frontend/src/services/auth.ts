import { DEMO_USER } from "@/data/demo"
import { apiRequest, setAccessToken } from "@/lib/api"
import type { TokenResponse, UserResponse } from "@/types/api"

export type AuthUser = {
  name: string
  mobile: string
  location: string
  preferredMarket: string
}

const AUTH_STORAGE_KEY = "agriprice-ai-mock-auth"

function readStoredUser(): AuthUser | null {
  try {
    const raw = localStorage.getItem(AUTH_STORAGE_KEY)
    if (!raw) return null
    return JSON.parse(raw) as AuthUser
  } catch {
    return null
  }
}

export function getMockSession(): AuthUser | null {
  return readStoredUser()
}

export async function loginWithApi(mobile: string, password: string): Promise<AuthUser> {
  const token = await apiRequest<TokenResponse>("/api/v1/auth/login", {
    method: "POST",
    body: { mobile_number: mobile, password },
  })
  setAccessToken(token.access_token)

  const profile = await apiRequest<UserResponse>("/api/v1/auth/me", { auth: true })
  const user: AuthUser = {
    ...DEMO_USER,
    name: profile.name,
    mobile: profile.mobile_number,
  }
  localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(user))
  return user
}

export async function signupWithApi(
  name: string,
  mobile: string,
  password: string
): Promise<AuthUser> {
  await apiRequest<UserResponse>("/api/v1/auth/signup", {
    method: "POST",
    body: { name, mobile_number: mobile, password },
  })
  return loginWithApi(mobile, password)
}

export function mockLogin(mobile: string, password: string): AuthUser {
  void password
  const user: AuthUser = {
    ...DEMO_USER,
    mobile,
  }
  localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(user))
  return user
}

export function mockSignup(name: string, mobile: string, password: string): AuthUser {
  void password
  const user: AuthUser = {
    ...DEMO_USER,
    name,
    mobile,
  }
  localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(user))
  return user
}

export function mockLogout() {
  localStorage.removeItem(AUTH_STORAGE_KEY)
  setAccessToken(null)
}

export function mockSaveProfile(user: AuthUser): AuthUser {
  localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(user))
  return user
}
