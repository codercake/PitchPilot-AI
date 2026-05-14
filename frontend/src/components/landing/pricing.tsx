"use client"

import { motion } from "framer-motion"
import { Check, ArrowRight } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { GlowOrb } from "@/components/ui/visual-flair"

const plans = [
  {
    name: "Starter",
    price: "₹0",
    description: "Free forever for individuals.",
    features: ["5 AI Proposals/mo", "Basic Invoicing", "Email Support"],
    variant: "outline" as const,
  },
  {
    name: "Growth",
    price: "₹999",
    description: "Best for scaling freelancers.",
    features: ["Unlimited AI Proposals", "Custom Branding", "Razorpay Integration", "Priority Support"],
    variant: "premium" as const,
    popular: true,
  },
  {
    name: "Agency",
    price: "₹2,499",
    description: "For established teams.",
    features: ["Everything in Growth", "Team Collaboration", "Advanced Analytics", "API Access"],
    variant: "outline" as const,
  },
]

export default function Pricing() {
  return (
    <section id="pricing" className="py-32 bg-black relative">
      <GlowOrb className="top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full h-full bg-primary/5" />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
        <div className="text-center mb-24">
          <h2 className="text-4xl md:text-6xl font-black  text-white tracking-tighter mb-4">
            PRICED TO GROW <br /> WITH YOU
          </h2>
          <p className="text-white/40 max-w-lg mx-auto">Simple, transparent pricing for any stage of your business.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {plans.map((plan, i) => (
            <motion.div
              key={plan.name}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              viewport={{ once: true }}
            >
              <Card className={`relative h-full flex flex-col border-white/5 ${plan.popular ? 'border-primary/30 ring-1 ring-primary/20 scale-105' : ''}`}>
                <CardHeader>
                  <CardTitle className="text-white">{plan.name}</CardTitle>
                  <div className="flex items-baseline space-x-2 mt-4">
                    <span className="text-5xl font-black text-white ">{plan.price}</span>
                    <span className="text-white/40 text-sm">/month</span>
                  </div>
                  <CardDescription className="mt-4">{plan.description}</CardDescription>
                </CardHeader>
                <CardContent className="flex-1">
                  <ul className="space-y-4">
                    {plan.features.map((feature) => (
                      <li key={feature} className="flex items-center text-sm text-white/60">
                        <Check className="h-4 w-4 text-primary mr-3 flex-shrink-0" />
                        {feature}
                      </li>
                    ))}
                  </ul>
                </CardContent>
                <CardFooter>
                  <Button variant={plan.variant} className="w-full rounded-full h-12" asChild>
                    <a href="/signup">
                      Get Started
                      <ArrowRight className="ml-2 h-4 w-4" />
                    </a>
                  </Button>
                </CardFooter>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
