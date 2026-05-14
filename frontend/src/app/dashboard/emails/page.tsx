"use client"

import { useState } from "react"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import * as z from "zod"
import { motion, AnimatePresence } from "framer-motion"
import { useMutation } from "@tanstack/react-query"
import apiClient from "@/lib/api-client"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Loader2, Sparkles, Mail, Copy, Check, Send, ArrowUpRight } from "lucide-react"
import { GlowOrb } from "@/components/ui/visual-flair"

const emailSchema = z.object({
  email_type: z.string(),
  recipient_name: z.string().min(1, "Recipient name is required"),
  context: z.string().min(5, "Please provide more context"),
  tone: z.string().default("professional"),
})

type EmailFormValues = z.infer<typeof emailSchema>

const emailTemplates = [
  { id: "follow_up", label: "Follow-up", icon: "👋", desc: "Nudge your leads" },
  { id: "payment_reminder", label: "Payment", icon: "💰", desc: "Get paid faster" },
  { id: "cold_outreach", label: "Outreach", icon: "🚀", desc: "Scale pipeline" },
  { id: "upsell", label: "Upsell", icon: "📈", desc: "Increase LTV" },
]

export default function EmailGeneratorPage() {
  const [generatedEmail, setGeneratedEmail] = useState<string>("")
  const [copied, setCopied] = useState(false)

  const { register, handleSubmit, setValue, watch, formState: { errors } } = useForm<EmailFormValues>({
    resolver: zodResolver(emailSchema),
    defaultValues: { email_type: "follow_up", tone: "professional" }
  })

  const selectedType = watch("email_type")

  const mutation = useMutation({
    mutationFn: async (data: EmailFormValues) => {
      const response = await apiClient.post("/emails/generate", data)
      return response.data
    },
    onSuccess: (data) => {
      setGeneratedEmail(data.content)
    }
  })

  const copyToClipboard = () => {
    navigator.clipboard.writeText(generatedEmail)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="space-y-10 pb-20 relative">
      <GlowOrb className="bottom-0 left-0 w-[400px] h-[400px] bg-primary/5" />

      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 relative z-10">
        <div className="space-y-1">
          <h1 className="text-4xl font-bold  tracking-tighter text-white">Email Forge</h1>
          <p className="text-sm text-white/30 font-medium">Craft high-conversion business communications with AI assistance.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 relative z-10">
        <div className="lg:col-span-5 space-y-6">
          <div className="grid grid-cols-2 gap-3">
            {emailTemplates.map((temp) => (
              <button
                key={temp.id}
                onClick={() => setValue("email_type", temp.id)}
                className={`p-6 rounded-[2rem] border transition-all duration-500 text-left space-y-3 relative overflow-hidden group ${
                  selectedType === temp.id 
                    ? "border-primary bg-primary/10 shadow-[0_0_30px_rgba(139,92,246,0.15)] scale-[1.02]" 
                    : "border-white/5 bg-white/[0.01] hover:border-white/10"
                }`}
              >
                <div className="text-2xl mb-2">{temp.icon}</div>
                <div>
                  <div className="text-[12px] font-black text-white uppercase tracking-wider">{temp.label}</div>
                  <div className="text-[10px] text-white/30 font-medium">{temp.desc}</div>
                </div>
                {selectedType === temp.id && (
                  <div className="absolute top-4 right-4 h-1.5 w-1.5 rounded-full bg-primary" />
                )}
              </button>
            ))}
          </div>

          <Card className="border-white/5 bg-white/[0.01]">
            <CardContent className="p-8">
              <form onSubmit={handleSubmit((data) => mutation.mutate(data))} className="space-y-8">
                <div className="space-y-2">
                  <Label className="text-[10px] font-bold uppercase tracking-widest text-white/40">Recipient Entity</Label>
                  <Input 
                    placeholder="e.g. Sarah Jenkins" 
                    className="bg-white/5 border-white/5 text-white h-11 rounded-xl"
                    {...register("recipient_name")} 
                  />
                </div>

                <div className="space-y-2">
                  <Label className="text-[10px] font-bold uppercase tracking-widest text-white/40">Communication Tone</Label>
                  <select 
                    className="w-full h-11 px-3 rounded-xl border border-white/5 bg-white/5 text-sm text-white/80 focus:ring-1 focus:ring-primary outline-none transition-all"
                    {...register("tone")}
                  >
                    <option value="professional">Formal / Executive</option>
                    <option value="friendly">Modern / Warm</option>
                    <option value="urgent">Direct / High Priority</option>
                    <option value="concise">Minimalist</option>
                  </select>
                </div>

                <div className="space-y-2">
                  <Label className="text-[10px] font-bold uppercase tracking-widest text-white/40">Strategic Intent</Label>
                  <Textarea 
                    placeholder="e.g. Asking for feedback on the latest design draft sent on Tuesday..." 
                    className="min-h-[140px] bg-white/5 border-white/5 text-white rounded-xl p-4"
                    {...register("context")}
                  />
                </div>

                <Button type="submit" variant="premium" className="w-full h-14 rounded-2xl group text-lg" disabled={mutation.isPending}>
                  {mutation.isPending ? (
                    <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                  ) : (
                    <>
                      <Sparkles className="mr-2 h-5 w-5 group-hover:rotate-12 transition-transform" />
                      Forge Draft
                    </>
                  )}
                </Button>
              </form>
            </CardContent>
          </Card>
        </div>

        <div className="lg:col-span-7">
          <AnimatePresence mode="wait">
            {!generatedEmail ? (
              <div className="h-full min-h-[500px] bg-[#0c0c0c] rounded-[3rem] border border-white/5 flex flex-col items-center justify-center p-12 text-center relative overflow-hidden">
                <Mail className="h-16 w-16 text-white/10 mb-6" />
                <p className="text-white/30 font-bold uppercase tracking-widest text-[11px]">Draft Output Console</p>
              </div>
            ) : (
              <motion.div
                initial={{ opacity: 0, scale: 0.98 }}
                animate={{ opacity: 1, scale: 1 }}
                className="space-y-6"
              >
                <div className="flex justify-between items-center px-2">
                  <h3 className="text-xs font-black uppercase tracking-[0.3em] text-white/40">Draft Version 1.0</h3>
                  <div className="flex space-x-2">
                    <Button variant="outline" size="sm" onClick={copyToClipboard} className="rounded-xl h-9 bg-white/[0.02] border-white/5">
                      {copied ? <Check className="h-3.5 w-3.5 text-emerald-500 mr-2" /> : <Copy className="h-3.5 w-3.5 mr-2 text-white/40" />}
                      {copied ? "Copied" : "Copy Content"}
                    </Button>
                  </div>
                </div>
                <Card className="border-white/5 bg-white/[0.01] min-h-[450px] shadow-2xl relative overflow-hidden group">
                   {/* Cinematic Header */}
                  <div className="h-12 bg-white/[0.03] border-b border-white/5 flex items-center px-6 space-x-2">
                     <div className="h-2.5 w-2.5 rounded-full bg-rose-500/50" />
                     <div className="h-2.5 w-2.5 rounded-full bg-amber-500/50" />
                     <div className="h-2.5 w-2.5 rounded-full bg-emerald-500/50" />
                  </div>
                  <CardContent className="p-10 whitespace-pre-wrap font-sans text-[15px] leading-relaxed text-white/80">
                    {generatedEmail}
                  </CardContent>
                  
                  <div className="absolute bottom-8 right-8">
                     <Button className="rounded-full h-12 px-8 bg-emerald-600 hover:bg-emerald-500 text-white shadow-lg shadow-emerald-900/20">
                       Deploy to Client <ArrowUpRight size={16} className="ml-2" />
                     </Button>
                  </div>
                </Card>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </div>
  )
}
