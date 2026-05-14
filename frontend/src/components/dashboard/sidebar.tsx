"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { motion } from "framer-motion"
import { 
  LayoutDashboard, 
  FileText, 
  Mail, 
  Receipt, 
  Settings, 
  CreditCard,
  Plane,
  ChevronLeft,
  ChevronRight,
  Command
} from "lucide-react"
import { useState } from "react"
import { cn } from "@/lib/utils"

const navigation = [
  { name: "Overview", href: "/dashboard", icon: LayoutDashboard },
  { name: "Proposals", href: "/dashboard/proposals", icon: FileText },
  { name: "Emails", href: "/dashboard/emails", icon: Mail },
  { name: "Invoices", href: "/dashboard/invoices", icon: Receipt },
  { name: "Billing", href: "/dashboard/billing", icon: CreditCard },
  { name: "Settings", href: "/dashboard/settings", icon: Settings },
]

export default function Sidebar() {
  const pathname = usePathname()
  const [isCollapsed, setIsCollapsed] = useState(false)

  return (
    <div 
      className={cn(
        "relative flex flex-col bg-[#080808] text-white/50 transition-all duration-500 border-r border-white/5",
        isCollapsed ? "w-20" : "w-64"
      )}
    >
      {/* Sidebar Toggle */}
      <button 
        onClick={() => setIsCollapsed(!isCollapsed)}
        className="absolute -right-3 top-24 bg-white/5 border border-white/10 text-white rounded-full p-1 z-50 hover:bg-white/10 transition-colors backdrop-blur-md"
      >
        {isCollapsed ? <ChevronRight size={12} /> : <ChevronLeft size={12} />}
      </button>

      {/* Logo */}
      <div className="h-20 flex items-center px-6 mb-4">
        <Link href="/dashboard" className="flex items-center space-x-3">
          <div className="h-8 w-8 bg-primary rounded-lg flex items-center justify-center shrink-0">
            <Plane className="h-4 w-4 text-white" />
          </div>
          {!isCollapsed && (
            <span className="text-lg font-bold  tracking-tighter text-white">
              PitchPilot<span className="text-primary">AI</span>
            </span>
          )}
        </Link>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 space-y-1">
        {navigation.map((item) => {
          const isActive = pathname === item.href
          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                "flex items-center space-x-3 px-3 py-2 rounded-xl transition-all duration-300 group relative",
                isActive 
                  ? "text-white bg-white/5" 
                  : "hover:text-white hover:bg-white/[0.02]"
              )}
            >
              {isActive && (
                <motion.div 
                  layoutId="active-nav"
                  className="absolute left-0 w-1 h-4 bg-primary rounded-full"
                />
              )}
              <item.icon className={cn("h-4 w-4 shrink-0 transition-colors", isActive ? "text-primary" : "group-hover:text-white/80")} />
              {!isCollapsed && <span className="font-medium text-[13px]">{item.name}</span>}
              {!isCollapsed && isActive && (
                 <div className="ml-auto h-1.5 w-1.5 rounded-full bg-primary" />
              )}
            </Link>
          )
        })}
      </nav>

      {/* Workspace Section */}
      {!isCollapsed && (
        <div className="p-4 mx-3 mb-6 bg-white/[0.02] border border-white/5 rounded-2xl">
          <div className="flex items-center space-x-2 mb-3">
             <div className="h-6 w-6 bg-indigo-500/20 rounded flex items-center justify-center text-[10px] font-bold text-indigo-400">FP</div>
             <span className="text-[11px] font-bold text-white/70">Freelance Pro</span>
          </div>
          <div className="w-full bg-white/5 h-1 rounded-full overflow-hidden">
             <div className="bg-primary w-2/3 h-full rounded-full" />
          </div>
          <p className="text-[9px] text-white/30 mt-2 font-mono uppercase tracking-widest">67% Usage</p>
        </div>
      )}
    </div>
  )
}
