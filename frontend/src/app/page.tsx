"use client"

import dynamic from "next/dynamic"
import Navbar from "@/components/landing/navbar"
import Hero from "@/components/landing/hero"
import Footer from "@/components/landing/footer"
import GSAPReveal from "@/components/ui/gsap-reveal"

// Lazy Load heavy sections
const BentoFeatures = dynamic(() => import("@/components/landing/bento-features"), { 
  loading: () => <div className="h-screen bg-black" />,
  ssr: false 
})

const Pricing = dynamic(() => import("@/components/landing/pricing"), { 
  loading: () => <div className="h-screen bg-black" />,
  ssr: false 
})

export default function Home() {
  return (
    <main className="min-h-screen bg-black">
      <Navbar />
      
      <GSAPReveal duration={1.5}>
        <Hero />
      </GSAPReveal>
      
      {/* Logos/Trust Section with GSAP */}
      <GSAPReveal delay={0.2} direction="up">
        <section className="py-24 border-y border-white/5 bg-white/[0.01]">
          <div className="max-w-7xl mx-auto px-4 text-center">
            <p className="text-[10px] font-bold uppercase tracking-[0.3em] text-white/30 mb-12">
              Trusted by founders at
            </p>
            <div className="flex flex-wrap justify-center items-center gap-12 md:gap-24 opacity-30 grayscale hover:grayscale-0 transition-all duration-500">
               <div className="text-2xl font-black text-white  italic">STRIPE</div>
               <div className="text-2xl font-black text-white  italic">VERCEL</div>
               <div className="text-2xl font-black text-white  italic">LINEAR</div>
               <div className="text-2xl font-black text-white  italic">RAYCAST</div>
            </div>
          </div>
        </section>
      </GSAPReveal>

      <GSAPReveal>
        <BentoFeatures />
      </GSAPReveal>

      <GSAPReveal>
        <Pricing />
      </GSAPReveal>
      
      {/* Final CTA with GSAP Reveal */}
      <GSAPReveal direction="up" distance={100}>
        <section className="py-40 relative overflow-hidden">
          <div className="max-w-4xl mx-auto px-4 text-center relative z-10">
            <h2 className="text-5xl md:text-7xl font-black  text-white tracking-tighter mb-12 leading-[0.9]">
              ENGINEER YOUR <br /> FUTURE TODAY.
            </h2>
            <div className="flex flex-col sm:flex-row justify-center items-center gap-6">
               <button className="h-14 px-12 bg-white text-black rounded-full font-bold text-lg hover:scale-105 transition-all shadow-[0_0_30px_rgba(255,255,255,0.2)]">
                 Start Building Free
               </button>
               <button className="h-14 px-12 border border-white/10 glass rounded-full font-bold text-lg text-white hover:bg-white/10 transition-colors">
                 Talk to Sales
               </button>
            </div>
          </div>
        </section>
      </GSAPReveal>

      <Footer />
    </main>
  )
}
