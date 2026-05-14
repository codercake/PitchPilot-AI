"use client"

import Link from "next/link"
import { motion } from "framer-motion"
import { Plane, Menu, X } from "lucide-react"
import { Button } from "@/components/ui/button"
import { useState, useEffect } from "react"
import { cn } from "@/lib/utils"

export default function Navbar() {
  const [isScrolled, setIsScrolled] = useState(false)
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  useEffect(() => {
    const handleScroll = () => setIsScrolled(window.scrollY > 20)
    window.addEventListener("scroll", handleScroll)
    return () => window.removeEventListener("scroll", handleScroll)
  }, [])

  return (
    <nav 
      className={cn(
        "fixed top-0 left-0 right-0 z-[100] transition-all duration-500 border-b",
        isScrolled 
          ? "bg-black/40 backdrop-blur-xl border-white/10 py-3" 
          : "bg-transparent border-transparent py-6"
      )}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center">
          <Link href="/" className="flex items-center space-x-3 group">
            <div className="h-10 w-10 bg-primary rounded-xl flex items-center justify-center shadow-[0_0_20px_rgba(139,92,246,0.4)] group-hover:scale-110 transition-transform">
              <Plane className="h-5 w-5 text-white" />
            </div>
            <span className="text-xl font-bold  tracking-tighter text-white">
              PitchPilot<span className="text-primary">AI</span>
            </span>
          </Link>

          <div className="hidden md:flex items-center space-x-10">
            {["Features", "Methodology", "Pricing", "Docs"].map((item) => (
              <Link 
                key={item} 
                href={`#${item.toLowerCase()}`} 
                className="text-sm font-medium text-white/60 hover:text-white transition-colors"
              >
                {item}
              </Link>
            ))}
          </div>

          <div className="hidden md:flex items-center space-x-4">
            <Link href="/login" className="text-sm font-medium text-white/60 hover:text-white mr-4">
              Log in
            </Link>
            <Button variant="default" size="sm" className="rounded-full px-8 shadow-xl" asChild>
              <Link href="/signup">Join Waitlist</Link>
            </Button>
          </div>

          <button className="md:hidden text-white" onClick={() => setMobileMenuOpen(!mobileMenuOpen)}>
            {mobileMenuOpen ? <X /> : <Menu />}
          </button>
        </div>
      </div>

      {/* Mobile Menu */}
      {mobileMenuOpen && (
        <motion.div 
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="md:hidden absolute top-full left-0 right-0 bg-black/95 backdrop-blur-2xl border-b border-white/10 p-6 space-y-6"
        >
          {["Features", "Pricing", "Methodology"].map((item) => (
            <Link key={item} href="#" className="block text-lg font-medium text-white/80">{item}</Link>
          ))}
          <Button className="w-full rounded-xl">Get Started</Button>
        </motion.div>
      )}
    </nav>
  )
}
