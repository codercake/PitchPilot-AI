"use client"

import { useQuery, useMutation } from "@tanstack/react-query"
import apiClient from "@/lib/api-client"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle, CardDescription, CardFooter } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Check, CreditCard, Zap, Shield, Crown, Loader2, ExternalLink } from "lucide-react"

const plans = [
  {
    name: "Free",
    price: "₹0",
    id: "free",
    features: ["5 AI Proposals/mo", "3 AI Emails/mo", "Basic Invoicing"],
    icon: Zap,
    color: "text-slate-500",
    bg: "bg-slate-50"
  },
  {
    name: "Pro",
    price: "₹999",
    id: "plan_pro_123", // This would be your Razorpay Plan ID
    features: ["Unlimited Proposals", "Unlimited Emails", "Custom Branding", "Priority Support"],
    icon: Shield,
    color: "text-primary",
    bg: "bg-primary/5",
    popular: true
  },
  {
    name: "Team",
    price: "₹2,499",
    id: "plan_team_456",
    features: ["Everything in Pro", "Up to 5 Team Members", "Shared Templates", "Advanced Analytics"],
    icon: Crown,
    color: "text-amber-500",
    bg: "bg-amber-50"
  },
]

export default function BillingPage() {
  // 1. Fetch current subscription
  const { data: subscription, isLoading } = useQuery({
    queryKey: ["subscription"],
    queryFn: async () => {
      const response = await apiClient.get("/auth/me") // We'd add a sub-relation here
      return { plan: "free", status: "active" } // Mock for now
    }
  })

  // 2. Mutation for upgrading
  const upgradeMutation = useMutation({
    mutationFn: async (planId: string) => {
      // Logic to call backend to create Razorpay subscription
      console.log("Upgrading to", planId)
    }
  })

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold  tracking-tight">Billing & Plans</h1>
        <p className="text-muted-foreground mt-2">Manage your subscription and billing details.</p>
      </div>

      {/* Current Plan Overview */}
      <Card className="border-none shadow-sm bg-slate-900 text-white overflow-hidden">
        <div className="absolute top-0 right-0 p-8 opacity-10">
          <CreditCard size={120} />
        </div>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="space-y-1">
              <CardTitle className=" text-white">Current Plan: {subscription?.plan?.toUpperCase()}</CardTitle>
              <CardDescription className="text-slate-400">Your plan renews on June 14, 2026</CardDescription>
            </div>
            <Badge className="bg-emerald-500 text-white border-none px-4 py-1">Active</Badge>
          </div>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-4">
            <div className="bg-white/10 rounded-2xl p-4">
              <p className="text-xs text-slate-400 mb-1 uppercase tracking-wider">AI Proposals</p>
              <p className="text-xl font-bold">12 / Unlimited</p>
            </div>
            <div className="bg-white/10 rounded-2xl p-4">
              <p className="text-xs text-slate-400 mb-1 uppercase tracking-wider">AI Emails</p>
              <p className="text-xl font-bold">45 / Unlimited</p>
            </div>
            <div className="bg-white/10 rounded-2xl p-4">
              <p className="text-xs text-slate-400 mb-1 uppercase tracking-wider">Storage Used</p>
              <p className="text-xl font-bold">1.2 GB / 10 GB</p>
            </div>
          </div>
        </CardContent>
        <CardFooter className="bg-white/5 border-t border-white/10 mt-6 flex justify-between items-center py-4">
          <span className="text-xs text-slate-400 italic">Payments secured by Razorpay</span>
          <Button variant="ghost" className="text-white hover:bg-white/10 text-xs h-8">
            View Billing History <ExternalLink size={12} className="ml-2" />
          </Button>
        </CardFooter>
      </Card>

      {/* Plans Selection */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 pt-8">
        {plans.map((plan) => {
          const isCurrent = subscription?.plan === plan.id
          return (
            <Card key={plan.id} className={`relative flex flex-col border-none shadow-sm ${plan.popular ? 'ring-2 ring-primary' : ''}`}>
              <CardHeader>
                <div className={`${plan.bg} ${plan.color} h-12 w-12 rounded-2xl flex items-center justify-center mb-4`}>
                  <plan.icon size={24} />
                </div>
                <CardTitle className="">{plan.name}</CardTitle>
                <div className="flex items-baseline space-x-1 mt-2">
                  <span className="text-3xl font-bold ">{plan.price}</span>
                  <span className="text-muted-foreground text-sm">/month</span>
                </div>
              </CardHeader>
              <CardContent className="flex-1">
                <ul className="space-y-4">
                  {plan.features.map((feature) => (
                    <li key={feature} className="flex items-center text-sm">
                      <Check className="h-4 w-4 text-emerald-500 mr-3 flex-shrink-0" />
                      {feature}
                    </li>
                  ))}
                </ul>
              </CardContent>
              <CardFooter>
                <Button 
                  className={`w-full rounded-xl h-11 ${isCurrent ? 'bg-slate-100 text-slate-400' : ''}`}
                  disabled={isCurrent || upgradeMutation.isPending}
                  onClick={() => upgradeMutation.mutate(plan.id)}
                >
                  {isCurrent ? "Current Plan" : `Upgrade to ${plan.name}`}
                </Button>
              </CardFooter>
            </Card>
          )
        })}
      </div>
    </div>
  )
}
