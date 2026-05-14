"use client"

import { motion } from "framer-motion"
import { Button } from "@/components/ui/button"
import { GradientText, GlowOrb, NoiseOverlay } from "@/components/ui/visual-flair"
import { Play, ArrowRight, Sparkles, Zap, ShieldCheck, BarChart3, Globe, Command } from "lucide-react"
import Link from "next/link"

export default function Hero() {
  return (
    <section className="relative min-h-screen flex items-center justify-center pt-32 pb-20 overflow-hidden bg-[#050505]">
      <NoiseOverlay />
      
      {/* Cinematic Background Elements */}
      <GlowOrb className="top-[-10%] left-[-10%] w-[60%] h-[60%] bg-indigo-500/10 blur-[160px]" />
      <GlowOrb className="bottom-[-10%] right-[-10%] w-[60%] h-[60%] bg-violet-500/10 blur-[160px]" />
      <div className="absolute top-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-white/10 to-transparent" />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10 text-center">
        {/* Release Badge */}
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          className="inline-flex items-center space-x-2 bg-white/[0.03] border border-white/10 rounded-full px-4 py-1.5 mb-10 backdrop-blur-2xl"
        >
          <span className="flex h-2 w-2 rounded-full bg-primary shadow-[0_0_10px_rgba(139,92,246,0.8)]" />
          <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-white/50">PitchPilot v2.0 is live</span>
          <div className="h-4 w-px bg-white/10 mx-2" />
          <span className="text-[10px] font-bold text-white/70 hover:text-white transition-colors cursor-pointer flex items-center">
             Read Changelog <ArrowRight size={10} className="ml-1" />
          </span>
        </motion.div>

        {/* Cinematic Headline */}
        <motion.h1
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
          className="text-7xl md:text-[9rem] font-black tracking-tighter text-white mb-10 leading-[0.8] py-2"
        >
          PITCH WITH <br />
          <GradientText className="text-glow">PRECISION.</GradientText>
        </motion.h1>

        {/* Refined Subtitle */}
        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2, duration: 0.8 }}
          className="text-lg md:text-xl text-white/40 max-w-2xl mx-auto mb-14 font-medium leading-relaxed tracking-tight"
        >
          The mission-critical business console for world-class freelancers. 
          Automate proposals, engineering drafts, and global billing with AI.
        </motion.p>

        {/* Premium CTAs */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3, duration: 0.8 }}
          className="flex flex-col sm:flex-row items-center justify-center space-y-4 sm:space-y-0 sm:space-x-6"
        >
          <Button variant="premium" size="lg" className="w-full sm:w-auto rounded-full px-12 h-14 text-lg font-bold shadow-[0_0_40px_rgba(139,92,246,0.3)] hover:scale-105 transition-all" asChild>
            <Link href="/signup">
              Deploy Your Console
              <ArrowRight className="ml-2 h-5 w-5" />
            </Link>
          </Button>
          <Button variant="outline" size="lg" className="w-full sm:w-auto rounded-full px-10 h-14 text-lg font-bold border-white/5 bg-white/[0.02] hover:bg-white/5 transition-all">
            <Play className="mr-2 h-4 w-4 fill-white" />
            Product Keynote
          </Button>
        </motion.div>

        {/* High-Fidelity Mockup Container */}
        <motion.div
          initial={{ opacity: 0, y: 60 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4, duration: 1, ease: [0.16, 1, 0.3, 1] }}
          className="mt-32 relative group"
        >
          {/* Mockup Outer Frame */}
          <div className="relative rounded-[3rem] border border-white/10 p-3 bg-white/[0.02] backdrop-blur-3xl shadow-[0_0_120px_rgba(0,0,0,0.8)] overflow-hidden">
            <div className="noise opacity-[0.05]" />
            <div className="rounded-[2.2rem] overflow-hidden border border-white/10 bg-[#080808] aspect-[16/10] relative">
              
              {/* Sidebar Mock */}
              <div className="absolute top-0 left-0 bottom-0 w-[20%] border-r border-white/5 p-6 space-y-6">
                 <div className="flex items-center space-x-2 mb-8">
                    <div className="h-5 w-5 bg-primary rounded" />
                    <div className="h-2 w-16 bg-white/10 rounded" />
                 </div>
                 {[1,2,3,4].map(i => (
                    <div key={i} className="flex items-center space-x-3">
                       <div className="h-3 w-3 bg-white/5 rounded" />
                       <div className="h-1.5 w-full bg-white/5 rounded" />
                    </div>
                 ))}
              </div>

              {/* Topbar Mock */}
              <div className="absolute top-0 left-[20%] right-0 h-16 border-b border-white/5 flex items-center px-8 justify-between">
                 <div className="h-8 w-48 bg-white/[0.03] rounded-lg border border-white/5" />
                 <div className="flex space-x-4">
                    <div className="h-8 w-8 rounded-full bg-white/10" />
                    <div className="h-8 w-8 rounded-full bg-white/10" />
                 </div>
              </div>

              {/* Content Mock */}
              <div className="absolute top-16 left-[20%] right-0 bottom-0 p-10 grid grid-cols-3 gap-6">
                 <div className="col-span-2 space-y-6">
                    <div className="h-12 w-1/4 bg-white/10 rounded-xl" />
                    <div className="h-64 bg-white/[0.02] border border-white/5 rounded-3xl" />
                    <div className="grid grid-cols-2 gap-4">
                       <div className="h-24 bg-white/[0.02] border border-white/5 rounded-2xl" />
                       <div className="h-24 bg-white/[0.02] border border-white/5 rounded-2xl" />
                    </div>
                 </div>
                 <div className="space-y-6">
                    <div className="h-full bg-white/[0.02] border border-white/5 rounded-3xl" />
                 </div>
              </div>

              {/* Floating UI Cards */}
              <div className="absolute top-[20%] right-[10%] w-56 h-32 glass rounded-3xl p-6 animate-float shadow-2xl border-white/20 z-20">
                 <div className="flex items-center space-x-3 mb-4">
                    <div className="h-10 w-10 bg-emerald-500/10 rounded-xl flex items-center justify-center">
                      <Zap className="h-5 w-5 text-emerald-500" />
                    </div>
                    <span className="text-[10px] font-bold text-white/50 uppercase tracking-widest">Active Velocity</span>
                 </div>
                 <div className="text-2xl font-black text-white">98.2%</div>
              </div>

              <div className="absolute bottom-[15%] left-[25%] w-64 h-32 glass rounded-3xl p-6 animate-float delay-1000 shadow-2xl border-white/20 z-20">
                 <div className="flex items-center space-x-3 mb-4">
                    <div className="h-10 w-10 bg-primary/10 rounded-xl flex items-center justify-center">
                      <Command className="h-5 w-5 text-primary" />
                    </div>
                    <span className="text-[10px] font-bold text-white/50 uppercase tracking-widest">AI Engine</span>
                 </div>
                 <div className="h-2 w-full bg-white/10 rounded-full overflow-hidden">
                    <div className="h-full bg-primary w-3/4 animate-pulse" />
                 </div>
              </div>
            </div>
          </div>
          
          {/* Shadow Glow under mockup */}
          <div className="absolute -bottom-10 left-1/2 -translate-x-1/2 w-3/4 h-20 bg-primary/20 blur-[100px] pointer-events-none" />
        </motion.div>
      </div>
    </section>
  )
}
