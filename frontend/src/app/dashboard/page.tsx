"use client"

import { useQuery } from "@tanstack/react-query"
import apiClient from "@/lib/api-client"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { 
  AreaChart,
  Area,
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer
} from "recharts"
import { 
  FileText, 
  Mail, 
  Receipt, 
  TrendingUp, 
  Loader2, 
  Plus, 
  ArrowUpRight,
  Zap
} from "lucide-react"
import Link from "next/link"
import { GlowOrb } from "@/components/ui/visual-flair"
import { cn } from "@/lib/utils"

export default function DashboardPage() {
  const { data: summary, isLoading: isSummaryLoading } = useQuery({
    queryKey: ["analytics-summary"],
    queryFn: async () => {
      const response = await apiClient.get("/analytics/summary")
      return response.data
    }
  })

  const { data: usageData } = useQuery({
    queryKey: ["usage-stats"],
    queryFn: async () => {
      const response = await apiClient.get("/analytics/usage-stats")
      return response.data
    }
  })

  if (isSummaryLoading) {
    return (
      <div className="h-[80vh] flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    )
  }

  const stats = [
    { name: "Net Revenue", value: `₹${summary?.total_revenue?.toLocaleString() || 0}`, icon: TrendingUp, trend: "+12.5%", color: "text-emerald-400" },
    { name: "AI Operations", value: summary?.ai_usage_30d || 0, icon: Zap, trend: "+5.2%", color: "text-primary" },
    { name: "Active Proposals", value: "12", icon: FileText, trend: "Stable", color: "text-blue-400" },
    { name: "Pending Payments", value: summary?.invoice_statuses?.sent || 0, icon: Receipt, trend: "-2", color: "text-amber-400" },
  ]

  return (
    <div className="space-y-10 pb-20">
      {/* Background Ambience */}
      <GlowOrb className="top-20 right-20 w-96 h-96 bg-primary/5" />

      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6">
        <div className="space-y-1">
          <h1 className="text-4xl font-bold  tracking-tighter text-white">Console</h1>
          <p className="text-sm text-white/30 font-medium">Monitoring business velocity and AI automation performance.</p>
        </div>
        <div className="flex space-x-3">
           <Button variant="outline" size="sm" className="rounded-xl px-5 border-white/5 bg-white/[0.02]">
             Export Report
           </Button>
           <Button variant="premium" size="sm" className="rounded-xl px-6" asChild>
              <Link href="/dashboard/proposals/new">
                <Plus size={16} className="mr-2" />
                New Project
              </Link>
           </Button>
        </div>
      </div>

      {/* KPI Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat, i) => (
          <Card key={i} className="border-white/5 bg-white/[0.01] hover:bg-white/[0.03] transition-colors">
            <CardHeader className="flex flex-row items-center justify-between pb-2 space-y-0">
              <CardTitle className="text-[11px] font-bold uppercase tracking-widest text-white/30">{stat.name}</CardTitle>
              <stat.icon className={cn("h-4 w-4", stat.color)} />
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-black  text-white">{stat.value}</div>
              <div className="flex items-center mt-2">
                 <span className={cn("text-[10px] font-bold px-1.5 py-0.5 rounded-md bg-white/5", stat.color)}>
                   {stat.trend}
                 </span>
                 <span className="text-[10px] text-white/20 ml-2 font-medium">vs prev. cycle</span>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Main Chart */}
        <Card className="lg:col-span-2 border-white/5 bg-white/[0.01] p-0 overflow-hidden">
          <CardHeader className="p-8">
            <CardTitle className="text-lg">Velocity Metrics</CardTitle>
            <CardDescription className="text-white/30 text-xs">AI-driven output and generation trends.</CardDescription>
          </CardHeader>
          <CardContent className="h-[350px] px-2 pb-6">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={usageData || []}>
                <defs>
                  <linearGradient id="colorCount" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#ffffff05" />
                <XAxis 
                  dataKey="day" 
                  axisLine={false} 
                  tickLine={false} 
                  tick={{ fontSize: 10, fill: "#ffffff20" }}
                  dy={10}
                />
                <YAxis 
                  axisLine={false} 
                  tickLine={false} 
                  tick={{ fontSize: 10, fill: "#ffffff20" }}
                />
                <Tooltip 
                  contentStyle={{ backgroundColor: "#0c0c0c", border: "1px solid #ffffff10", borderRadius: "12px", color: "#fff" }}
                  itemStyle={{ fontSize: "12px", fontWeight: "bold" }}
                />
                <Area 
                  type="monotone" 
                  dataKey="count" 
                  stroke="hsl(var(--primary))" 
                  strokeWidth={3}
                  fillOpacity={1} 
                  fill="url(#colorCount)" 
                />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Activity Feed */}
        <Card className="border-white/5 bg-white/[0.01]">
          <CardHeader>
            <CardTitle className="text-lg">Recent Events</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              {[1, 2, 3, 4].map((i) => (
                <div key={i} className="flex items-start space-x-4 group cursor-pointer">
                  <div className="h-8 w-8 rounded-xl bg-white/5 border border-white/5 flex items-center justify-center group-hover:bg-primary/20 transition-colors">
                    <Zap size={14} className="text-white/40 group-hover:text-primary transition-colors" />
                  </div>
                  <div className="flex-1 border-b border-white/5 pb-4 last:border-0">
                    <p className="text-[13px] font-bold text-white/80">Proposal Generated</p>
                    <p className="text-[11px] text-white/30 mt-1">Acme Global • 2 mins ago</p>
                  </div>
                  <ArrowUpRight size={14} className="text-white/20" />
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
