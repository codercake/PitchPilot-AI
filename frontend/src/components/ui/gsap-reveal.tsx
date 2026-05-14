"use client"

import { useEffect, useRef } from "react"
import gsap from "gsap"
import { ScrollTrigger } from "gsap/dist/ScrollTrigger"

if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger)
}

interface GSAPRevealProps {
  children: React.ReactNode
  direction?: "up" | "down" | "left" | "right"
  delay?: number
  duration?: number
  distance?: number
  className?: string
}

export default function GSAPReveal({
  children,
  direction = "up",
  delay = 0,
  duration = 1,
  distance = 50,
  className = ""
}: GSAPRevealProps) {
  const elementRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    // WCAG: Respect reduced motion preferences
    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches
    if (prefersReducedMotion) return

    const element = elementRef.current
    if (!element) return

    const getVars = () => {
      switch (direction) {
        case "up": return { y: distance, x: 0 }
        case "down": return { y: -distance, x: 0 }
        case "left": return { x: distance, y: 0 }
        case "right": return { x: -distance, y: 0 }
        default: return { y: distance, x: 0 }
      }
    }

    const { x, y } = getVars()

    gsap.fromTo(element, 
      { 
        opacity: 0, 
        x, 
        y 
      },
      {
        opacity: 1,
        x: 0,
        y: 0,
        duration,
        delay,
        ease: "power3.out",
        scrollTrigger: {
          trigger: element,
          start: "top 85%",
          toggleActions: "play none none none"
        }
      }
    )
  }, [direction, delay, duration, distance])

  return (
    <div ref={elementRef} className={className}>
      {children}
    </div>
  )
}
