"use client"

import { cn } from "@/lib/utils"

export function NoiseOverlay() {
  return <div className="noise absolute inset-0 z-[1] pointer-events-none" />
}

export function GlowOrb({ className }: { className?: string }) {
  return (
    <div className={cn(
      "absolute rounded-full bg-primary/20 blur-[120px] animate-glow",
      className
    )} />
  )
}

export function GradientText({ children, className }: { children: React.ReactNode, className?: string }) {
  return (
    <span className={cn(
      "bg-clip-text text-transparent bg-gradient-to-br from-white via-white/90 to-white/50",
      className
    )}>
      {children}
    </span>
  )
}
