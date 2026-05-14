"use client"

import { motion } from "framer-motion"
import { Card } from "@/components/ui/card"
import { Sparkles, Mail, Zap, ShieldCheck, BarChart3, Clock, ArrowRight } from "lucide-react"

const features = [
  {
    title: "AI Proposal Engine",
    description: "Generate structured, persuasive proposals in seconds.",
    icon: Sparkles,
    className: "md:col-span-2 md:row-span-2 bg-gradient-to-br from-primary/20 to-transparent",
    image: "✨"
  },
  {
    title: "Email Magic",
    description: "Perfect follow-ups that close deals.",
    icon: Mail,
    className: "md:col-span-1 md:row-span-1",
  },
  {
    title: "Analytics",
    description: "Track growth in real-time.",
    icon: BarChart3,
    className: "md:col-span-1 md:row-span-1",
  },
  {
    title: "Global Payments",
    description: "Razorpay-powered local and global billing.",
    icon: ShieldCheck,
    className: "md:col-span-2 md:row-span-1",
  },
]

export default function BentoFeatures() {
  return (
    <section id="features" className="py-32 bg-black relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-24">
          <motion.span 
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            className="text-primary font-bold uppercase tracking-[0.3em] text-[10px] mb-4 block"
          >
            Capabilities
          </motion.span>
          <h2 className="text-4xl md:text-6xl font-black  text-white tracking-tighter">
            THE OPERATING SYSTEM <br /> FOR MODERN FREELANCERS
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 auto-rows-[250px]">
          {features.map((feature, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              viewport={{ once: true }}
              className={feature.className}
            >
              <Card className="h-full relative overflow-hidden flex flex-col justify-end p-8 border-white/5 hover:border-primary/50 transition-colors duration-500">
                <div className="absolute top-6 left-6 h-12 w-12 bg-white/5 rounded-2xl flex items-center justify-center group-hover:scale-110 transition-transform">
                  <feature.icon className="h-6 w-6 text-white/70" />
                </div>
                
                <div className="relative z-10">
                  <h3 className="text-xl font-bold text-white mb-2">{feature.title}</h3>
                  <p className="text-sm text-white/40 leading-relaxed max-w-[200px]">
                    {feature.description}
                  </p>
                </div>

                {/* Decorative Elements */}
                <div className="absolute -bottom-6 -right-6 text-[120px] opacity-[0.03] font-black select-none">
                  {feature.title[0]}
                </div>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
