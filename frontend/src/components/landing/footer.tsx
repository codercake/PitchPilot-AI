import Link from "next/link"
import { Plane } from "lucide-react"

export default function Footer() {
  return (
    <footer className="bg-black border-t border-white/5 py-24 relative overflow-hidden">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-16">
          <div className="space-y-6 md:col-span-1">
            <Link href="/" className="flex items-center space-x-3">
              <div className="h-8 w-8 bg-primary rounded-lg flex items-center justify-center">
                <Plane className="h-4 w-4 text-white" />
              </div>
              <span className="text-lg font-bold  tracking-tighter text-white">
                PitchPilot<span className="text-primary">AI</span>
              </span>
            </Link>
            <p className="text-sm text-white/30 leading-relaxed font-medium">
              The mission-control for the modern freelancer. Engineered for precision and scale.
            </p>
          </div>

          <div>
            <h4 className="text-[10px] font-bold uppercase tracking-[0.3em] text-white/40 mb-6">Product</h4>
            <ul className="space-y-4 text-sm text-white/60 font-medium">
              <li><Link href="#features" className="hover:text-primary transition-colors">Features</Link></li>
              <li><Link href="#pricing" className="hover:text-primary transition-colors">Pricing</Link></li>
              <li><Link href="/demo" className="hover:text-primary transition-colors">Demo</Link></li>
              <li><Link href="/roadmap" className="hover:text-primary transition-colors">Roadmap</Link></li>
            </ul>
          </div>

          <div>
            <h4 className="text-[10px] font-bold uppercase tracking-[0.3em] text-white/40 mb-6">Company</h4>
            <ul className="space-y-4 text-sm text-white/60 font-medium">
              <li><Link href="/about" className="hover:text-primary transition-colors">About Us</Link></li>
              <li><Link href="/careers" className="hover:text-primary transition-colors">Careers</Link></li>
              <li><Link href="/blog" className="hover:text-primary transition-colors">Blog</Link></li>
              <li><Link href="/privacy" className="hover:text-primary transition-colors">Privacy Policy</Link></li>
            </ul>
          </div>

          <div>
            <h4 className="text-[10px] font-bold uppercase tracking-[0.3em] text-white/40 mb-6">Support</h4>
            <ul className="space-y-4 text-sm text-white/60 font-medium">
              <li><Link href="/docs" className="hover:text-primary transition-colors">Documentation</Link></li>
              <li><Link href="/help" className="hover:text-primary transition-colors">Help Center</Link></li>
              <li><Link href="/contact" className="hover:text-primary transition-colors">Contact Support</Link></li>
            </ul>
          </div>
        </div>
        
        <div className="mt-24 pt-8 border-t border-white/5 flex flex-col md:flex-row justify-between items-center gap-6">
          <p className="text-[11px] font-bold text-white/20 uppercase tracking-widest">
            &copy; {new Date().getFullYear()} PitchPilot AI. All rights reserved.
          </p>
          <div className="flex space-x-8 text-[11px] font-bold text-white/20 uppercase tracking-widest">
             <Link href="#" className="hover:text-white transition-colors">Terms of Service</Link>
             <Link href="#" className="hover:text-white transition-colors">Cookies</Link>
             <Link href="#" className="hover:text-white transition-colors">Security</Link>
          </div>
        </div>
      </div>
    </footer>
  )
}
