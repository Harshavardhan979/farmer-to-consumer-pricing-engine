import { useState, type FormEvent } from "react"
import { Link, useNavigate } from "react-router-dom"
import { z } from "zod"

import { AiDisclaimer } from "@/components/layout/AiDisclaimer"
import { PublicHeader } from "@/components/layout/PublicHeader"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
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
import { useAuth } from "@/hooks/useAuth"

const loginSchema = z.object({
  mobile: z
    .string()
    .trim()
    .regex(/^[6-9]\d{9}$/, "Enter a valid 10-digit mobile number"),
  password: z.string().min(6, "Password must be at least 6 characters"),
})

export function LoginPage() {
  const navigate = useNavigate()
  const { login } = useAuth()
  const [mobile, setMobile] = useState("")
  const [password, setPassword] = useState("")
  const [errors, setErrors] = useState<Record<string, string>>({})

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    const result = loginSchema.safeParse({ mobile, password })
    if (!result.success) {
      const nextErrors: Record<string, string> = {}
      for (const issue of result.error.issues) {
        const key = String(issue.path[0])
        if (!nextErrors[key]) nextErrors[key] = issue.message
      }
      setErrors(nextErrors)
      return
    }
    setErrors({})
    try {
      await login(result.data.mobile, result.data.password)
      navigate("/dashboard")
    } catch (error) {
      setErrors({ mobile: error instanceof Error ? error.message : "Login failed" })
    }
  }

  return (
    <div className="min-h-svh bg-background">
      <PublicHeader />
      <main className="mx-auto flex max-w-md flex-col px-4 py-12">
        <Card>
          <CardHeader>
            <CardTitle>Login</CardTitle>
            <CardDescription>
              Use your mobile number and password. No OTP is required.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={onSubmit} className="space-y-5">
              <FieldGroup>
                <Field data-invalid={Boolean(errors.mobile) || undefined}>
                  <FieldLabel htmlFor="mobile">Mobile Number</FieldLabel>
                  <Input
                    id="mobile"
                    inputMode="numeric"
                    value={mobile}
                    onChange={(event) => setMobile(event.target.value)}
                    autoComplete="tel"
                  />
                  <FieldError>{errors.mobile}</FieldError>
                </Field>
                <Field data-invalid={Boolean(errors.password) || undefined}>
                  <FieldLabel htmlFor="password">Password</FieldLabel>
                  <Input
                    id="password"
                    type="password"
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    autoComplete="current-password"
                  />
                  <FieldError>{errors.password}</FieldError>
                </Field>
              </FieldGroup>
              <Button type="submit" className="w-full">
                Login
              </Button>
            </form>
            <p className="mt-4 text-sm text-muted-foreground">
              Don&apos;t have an account?{" "}
              <Link to="/signup" className="font-medium text-foreground underline">
                Create account
              </Link>
            </p>
          </CardContent>
        </Card>
      </main>
      <AiDisclaimer className="px-4 pb-6" />
    </div>
  )
}
