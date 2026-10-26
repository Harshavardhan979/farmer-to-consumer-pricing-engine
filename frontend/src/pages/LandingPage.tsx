import { Link } from "react-router-dom"
import {
  CalendarClock,
  CloudSun,
  LineChart,
  MapPin,
  ShieldCheck,
  Sprout,
} from "lucide-react"

import { AiDisclaimer } from "@/components/layout/AiDisclaimer"
import { PublicHeader } from "@/components/layout/PublicHeader"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

const STEPS = [
  {
    step: "1",
    title: "Enter Your Produce",
    description: "Add crop, quantity, harvest date and current freshness.",
  },
  {
    step: "2",
    title: "AI Analyzes Market Conditions",
    description: "The system reviews market price, demand, weather and spoilage risk.",
  },
  {
    step: "3",
    title: "Get Your Selling Recommendation",
    description: "See price, best time, best market and expected revenue.",
  },
]

const FEATURES = [
  {
    title: "AI Price Prediction",
    description: "Estimate a selling price that reflects current market conditions.",
    icon: LineChart,
  },
  {
    title: "Demand Forecast",
    description: "Understand how much produce nearby markets are likely to absorb.",
    icon: CloudSun,
  },
  {
    title: "Freshness & Spoilage Risk",
    description: "Track produce quality so you can sell before losses grow.",
    icon: ShieldCheck,
  },
  {
    title: "Best Selling Time",
    description: "Get a clear window for when to take produce to market.",
    icon: CalendarClock,
  },
  {
    title: "Best Market Recommendation",
    description: "Compare nearby markets by price, distance and expected return.",
    icon: MapPin,
  },
]

export function LandingPage() {
  return (
    <div className="min-h-svh bg-background">
      <PublicHeader />
      <main className="mx-auto max-w-5xl px-4 py-12 md:py-16">
        <section className="max-w-3xl space-y-6">
          <div className="inline-flex items-center gap-2 rounded-full border px-3 py-1 text-sm text-muted-foreground">
            <Sprout className="size-4" />
            Pricing guidance for perishable produce
          </div>
          <h1 className="font-heading text-3xl leading-tight font-medium tracking-tight md:text-5xl">
            Sell Smarter. Get the Right Price at the Right Time.
          </h1>
          <p className="max-w-2xl text-base text-muted-foreground md:text-lg">
            AgriPrice AI analyzes market prices, demand, weather and produce
            freshness to help farmers decide when, where and at what price to
            sell.
          </p>
          <div className="flex flex-wrap gap-3">
            <Button size="lg" render={<Link to="/signup" />}>
              Get Started
            </Button>
            <Button size="lg" variant="outline" render={<Link to="/login" />}>
              Login
            </Button>
          </div>
        </section>

        <section className="mt-16 grid gap-4 md:grid-cols-3">
          {STEPS.map((item) => (
            <Card key={item.step}>
              <CardHeader>
                <p className="text-sm text-muted-foreground">Step {item.step}</p>
                <CardTitle>{item.title}</CardTitle>
                <CardDescription>{item.description}</CardDescription>
              </CardHeader>
            </Card>
          ))}
        </section>

        <section className="mt-16 space-y-6">
          <div>
            <h2 className="font-heading text-2xl font-medium">What you get</h2>
            <p className="mt-2 text-muted-foreground">
              Clear selling guidance, without a complicated dashboard.
            </p>
          </div>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map((feature) => (
              <Card key={feature.title}>
                <CardHeader>
                  <feature.icon className="size-5 text-primary" />
                  <CardTitle>{feature.title}</CardTitle>
                  <CardDescription>{feature.description}</CardDescription>
                </CardHeader>
              </Card>
            ))}
          </div>
        </section>
      </main>
      <AiDisclaimer className="mx-auto max-w-5xl px-4 pb-8" />
    </div>
  )
}
