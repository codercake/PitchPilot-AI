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
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Loader2, Sparkles, FileText, CheckCircle2, ArrowRight, Download, Copy, Target, Briefcase, IndianRupee, Calendar } from "lucide-react"
import { GlowOrb } from "@/components/ui/visual-flair"
import { Badge } from "@/components/ui/badge"

const proposalSchema = z.object({
  client_name: z.string().min(1, "Client name is required"),
  industry: z.string().min(1, "Industry is required"),
  budget: z.string().min(1, "Budget is required"),
  timeline: z.string().min(1, "Timeline is required"),
  tone: z.string().default("professional"),
  additional_details: z.string().optional(),
})

type ProposalFormValues = z.infer<typeof proposalSchema>

export default function NewProposalPage() {
  const [generatedProposal, setGeneratedProposal] = useState<any>(null)

  const { register, handleSubmit, formState: { errors } } = useForm<ProposalFormValues>({
    resolver: zodResolver(proposalSchema),
    defaultValues: { tone: "professional" }
  })

  const mutation = useMutation({
    mutationFn: async (data: ProposalFormValues) => {
      const response = await apiClient.post("/proposals/generate", data)
      return response.data
    },
    onSuccess: (data) => {
      setGeneratedProposal(data.content)
    }
  })

  const onSubmit = (data: ProposalFormValues) => {
    mutation.mutate(data)
  }

  const handleCopy = () => {
    if (!generatedProposal) return
    const text = `
# ${generatedProposal.title}
Architected for ${mutation.variables?.client_name}

## Strategic Summary
${generatedProposal.executive_summary}

## Strategic Vision
${generatedProposal.strategic_vision}

## Scope of Work
${generatedProposal.scope_of_work?.join("\n- ")}

## Deliverables
${generatedProposal.deliverables?.join("\n- ")}

## Investment Strategy
${generatedProposal.pricing_strategy}
    `.trim()
    
    navigator.clipboard.writeText(text)
    alert("Proposal copied to clipboard!")
  }

  const handleExport = () => {
    window.print()
  }

  return (
    <div className="space-y-10 pb-20 relative">
      <GlowOrb className="top-0 right-0 w-[500px] h-[500px] bg-primary/5" />
      
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 relative z-10">
        <div className="space-y-1">
          <h1 className="text-4xl font-bold  tracking-tighter text-white">Proposal Engine</h1>
          <p className="text-sm text-white/30 font-medium">Engineer winning project blueprints with AI-driven precision.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 relative z-10">
        {/* Form Section */}
        <div className="lg:col-span-5 space-y-6">
          <Card className="border-white/5 bg-white/[0.01] overflow-hidden">
            <div className="h-1.5 w-full bg-gradient-to-r from-primary/50 via-primary to-primary/50" />
            <CardHeader className="p-8">
              <CardTitle className="text-xl">Project Configuration</CardTitle>
              <CardDescription className="text-white/30">Define the parameters for your AI architect.</CardDescription>
            </CardHeader>
            <CardContent className="p-8 pt-0">
              <form onSubmit={handleSubmit(onSubmit)} className="space-y-8">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label className="text-[10px] font-bold uppercase tracking-widest text-white/40">Client</Label>
                    <Input 
                      placeholder="e.g. Acme Corp" 
                      className="bg-white/5 border-white/5 text-white h-11 rounded-xl"
                      {...register("client_name")} 
                    />
                  </div>
                  <div className="space-y-2">
                    <Label className="text-[10px] font-bold uppercase tracking-widest text-white/40">Vertical</Label>
                    <Input 
                      placeholder="e.g. Fintech" 
                      className="bg-white/5 border-white/5 text-white h-11 rounded-xl"
                      {...register("industry")} 
                    />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label className="text-[10px] font-bold uppercase tracking-widest text-white/40">Capital</Label>
                    <Input 
                      placeholder="e.g. ₹1.5L+" 
                      className="bg-white/5 border-white/5 text-white h-11 rounded-xl"
                      {...register("budget")} 
                    />
                  </div>
                  <div className="space-y-2">
                    <Label className="text-[10px] font-bold uppercase tracking-widest text-white/40">Delivery</Label>
                    <Input 
                      placeholder="e.g. 6 Weeks" 
                      className="bg-white/5 border-white/5 text-white h-11 rounded-xl"
                      {...register("timeline")} 
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <Label className="text-[10px] font-bold uppercase tracking-widest text-white/40">Brand Voice</Label>
                  <select 
                    className="w-full h-11 px-3 rounded-xl border border-white/5 bg-white/5 text-sm text-white/80 focus:ring-1 focus:ring-primary outline-none transition-all"
                    {...register("tone")}
                  >
                    <option value="professional">Executive & Sharp</option>
                    <option value="friendly">Modern & Collaborative</option>
                    <option value="persuasive">High-Conversion / Bold</option>
                  </select>
                </div>

                <div className="space-y-2">
                  <Label className="text-[10px] font-bold uppercase tracking-widest text-white/40">Technical Context</Label>
                  <Textarea 
                    placeholder="Specific requirements, tech stack, or unique value points..." 
                    className="min-h-[120px] bg-white/5 border-white/5 text-white rounded-xl p-4"
                    {...register("additional_details")}
                  />
                </div>

                <Button type="submit" variant="premium" className="w-full h-14 rounded-2xl group text-lg" disabled={mutation.isPending}>
                  {mutation.isPending ? (
                    <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                  ) : (
                    <>
                      <Sparkles className="mr-2 h-5 w-5 group-hover:rotate-12 transition-transform" />
                      Synthesize Proposal
                    </>
                  )}
                </Button>
              </form>
            </CardContent>
          </Card>
        </div>

        {/* Preview Section */}
        <div className="lg:col-span-7">
          <AnimatePresence mode="wait">
            {!generatedProposal ? (
              <motion.div
                key="empty"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="h-full min-h-[500px] border border-white/5 bg-white/[0.01] rounded-[2.5rem] flex flex-col items-center justify-center p-12 text-center relative overflow-hidden"
              >
                <div className="h-20 w-20 bg-white/5 border border-white/5 rounded-3xl flex items-center justify-center mb-8">
                  <FileText className="h-10 w-10 text-white/20" />
                </div>
                <h3 className="text-xl font-bold  text-white mb-3">Awaiting Configuration</h3>
                <p className="text-sm text-white/30 max-w-xs leading-relaxed font-medium">
                  Input your project parameters on the left to begin the AI synthesis process.
                </p>
                <div className="absolute inset-x-0 bottom-0 h-32 bg-gradient-to-t from-primary/5 to-transparent" />
              </motion.div>
            ) : (
              <motion.div
                key="content"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="space-y-6"
              >
                <div className="flex items-center justify-between mb-2">
                   <div className="flex items-center space-x-2">
                      <div className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
                      <span className="text-[10px] font-bold uppercase tracking-widest text-white/40">Synthesis Complete</span>
                   </div>
                   <div className="flex space-x-3">
                       <Button variant="outline" size="sm" className="rounded-xl h-9 bg-white/[0.02] border-white/5" onClick={handleCopy}>
                         <Copy size={14} className="mr-2" /> Copy Markdown
                       </Button>
                       <Button variant="outline" size="sm" className="rounded-xl h-9 bg-white/[0.02] border-white/5" onClick={handleExport}>
                         <Download size={14} className="mr-2" /> PDF Export
                       </Button>
                   </div>
                </div>

                <Card className="border-white/5 bg-white/[0.01] shadow-[0_0_100px_rgba(0,0,0,0.5)]">
                  <div className="p-10 space-y-12">
                    <div className="space-y-4">
                      <Badge className="bg-primary/20 text-primary border-none rounded-md px-3">PROPOSAL V1.0</Badge>
                      <h2 className="text-4xl font-black  text-white tracking-tighter leading-none">{generatedProposal.title}</h2>
                      <p className="text-white/40 text-sm font-medium italic">Project Architected for {mutation.variables?.client_name}</p>
                    </div>

                    <div className="space-y-6">
                       <h4 className="text-[11px] font-bold uppercase tracking-[0.3em] text-primary border-b border-white/5 pb-3">Strategic Summary</h4>
                       <p className="text-[15px] leading-relaxed text-white/70 font-medium">
                        {generatedProposal.executive_summary}
                       </p>
                    </div>

                    {generatedProposal.strategic_vision && (
                       <div className="space-y-6 bg-primary/5 p-8 rounded-3xl border border-primary/10">
                          <h4 className="text-[11px] font-bold uppercase tracking-[0.3em] text-primary flex items-center">
                            <Target size={14} className="mr-2" /> Strategic Vision
                          </h4>
                          <p className="text-[14px] leading-relaxed text-white/80 font-medium">
                           {generatedProposal.strategic_vision}
                          </p>
                       </div>
                     )}

                    <div className="grid grid-cols-2 gap-8">
                       <div className="space-y-6">
                          <h4 className="text-[11px] font-bold uppercase tracking-[0.3em] text-primary border-b border-white/5 pb-3">Scope of Work</h4>
                          <ul className="space-y-4">
                            {generatedProposal.scope_of_work?.map((item: string, i: number) => (
                              <li key={i} className="flex items-start text-sm text-white/50 font-medium leading-snug">
                                <ArrowRight className="h-4 w-4 text-primary mr-3 mt-0.5 shrink-0" />
                                {item}
                              </li>
                            ))}
                          </ul>
                       </div>
                       <div className="space-y-6">
                          <h4 className="text-[11px] font-bold uppercase tracking-[0.3em] text-primary border-b border-white/5 pb-3">Core Deliverables</h4>
                          <div className="grid grid-cols-1 gap-3">
                            {generatedProposal.deliverables?.map((item: string, i: number) => (
                              <div key={i} className="bg-white/[0.03] border border-white/5 p-4 rounded-2xl text-[13px] font-bold text-white/80 flex items-center">
                                <CheckCircle2 className="h-4 w-4 text-emerald-500/50 mr-3" />
                                {item}
                              </div>
                            ))}
                          </div>
                       </div>
                    </div>

                    <div className="bg-white/[0.02] border border-white/5 rounded-3xl p-8 relative overflow-hidden">
                       <div className="absolute top-0 right-0 p-4 opacity-5">
                          <IndianRupee size={80} />
                       </div>
                       <h4 className="text-[11px] font-bold uppercase tracking-[0.3em] text-primary mb-4">Investment Strategy</h4>
                       <p className="text-sm leading-relaxed text-white/60 font-medium">
                        {generatedProposal.pricing_strategy}
                       </p>
                    </div>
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
