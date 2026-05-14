"use client"

import { motion } from "framer-motion"
import { Plane } from "lucide-react"
import Link from "next/link"
import { NoiseOverlay, GlowOrb } from "@/components/ui/visual-flair"

export default function AuthLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <div className="min-h-screen bg-[#050505] flex items-center justify-center relative overflow-hidden p-6">
      <NoiseOverlay />
      <GlowOrb className="top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-primary/10" />
      
      <div className="absolute top-12 left-12">
        <Link href="/" className="flex items-center space-x-3 group">
          <div className="h-10 w-10 bg-primary rounded-xl flex items-center justify-center shadow-[0_0_20px_rgba(139,92,246,0.3)]">
            <Plane className="h-5 w-5 text-white" />
          </div>
          <span className="text-xl font-bold  tracking-tighter text-white">
            PitchPilot<span className="text-primary">AI</span>
          </span>
        </Link>
      </div>

      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.5 }}
        className="w-full max-w-md relative z-10"
      >
        {children}
      </motion.div>
      
      <div className="absolute bottom-12 text-center w-full">
        <p className="text-[10px] uppercase tracking-[0.3em] text-white/20 font-bold">
          Encrypted & Secured by PitchPilot
        </p>
      </div>
    </div>
  )
}
