"use client"

import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import * as z from "zod"
import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { useAuth } from "@/hooks/use-auth"
import { Loader2, ArrowRight, Github } from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle, CardDescription, CardFooter } from "@/components/ui/card"

const signupSchema = z.object({
  full_name: z.string().min(2, "Name must be at least 2 characters"),
  email: z.string().email("Invalid email address"),
  password: z.string().min(8, "Password must be at least 8 characters"),
  company_name: z.string().optional(),
})

type SignupFormValues = z.infer<typeof signupSchema>

export default function SignupPage() {
  const { signup } = useAuth()
  
  const { register, handleSubmit, formState: { errors } } = useForm<SignupFormValues>({
    resolver: zodResolver(signupSchema),
  })

  const onSubmit = (data: SignupFormValues) => {
    signup.mutate(data)
  }

  return (
    <Card className="border-white/10 bg-white/[0.02] backdrop-blur-3xl shadow-[0_0_50px_rgba(0,0,0,0.5)]">
      <CardHeader className="text-center space-y-2 pb-8">
        <CardTitle className="text-3xl font-bold font-outfit tracking-tighter text-white">Create Console</CardTitle>
        <CardDescription className="text-white/40">Join the next generation of freelance engineering.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="full_name" className="text-white/50 text-[11px] uppercase tracking-wider font-bold">Full Name</Label>
              <Input 
                id="full_name" 
                placeholder="John Doe" 
                className="bg-white/5 border-white/10 text-white rounded-xl h-11" 
                {...register("full_name")} 
              />
              {errors.full_name && <p className="text-xs text-red-500 font-medium">{errors.full_name.message}</p>}
            </div>
            <div className="space-y-2">
              <Label htmlFor="company_name" className="text-white/50 text-[11px] uppercase tracking-wider font-bold">Agency (Optional)</Label>
              <Input 
                id="company_name" 
                placeholder="Acme Inc." 
                className="bg-white/5 border-white/10 text-white rounded-xl h-11" 
                {...register("company_name")} 
              />
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="email" className="text-white/50 text-[11px] uppercase tracking-wider font-bold">Email Address</Label>
            <Input 
              id="email" 
              type="email" 
              placeholder="name@company.com" 
              className="bg-white/5 border-white/10 text-white rounded-xl h-11" 
              {...register("email")} 
            />
            {errors.email && <p className="text-xs text-red-500 font-medium">{errors.email.message}</p>}
          </div>

          <div className="space-y-2">
            <Label htmlFor="password" className="text-white/50 text-[11px] uppercase tracking-wider font-bold">Access Password</Label>
            <Input 
              id="password" 
              type="password" 
              placeholder="Min. 8 characters"
              className="bg-white/5 border-white/10 text-white rounded-xl h-11" 
              {...register("password")} 
            />
            {errors.password && <p className="text-xs text-red-500 font-medium">{errors.password.message}</p>}
          </div>

          <Button type="submit" className="w-full rounded-xl h-12 mt-4 font-bold" disabled={signup.isPending}>
            {signup.isPending ? <Loader2 className="animate-spin h-5 w-5" /> : "Deploy Account"}
          </Button>
        </form>

        <div className="relative">
          <div className="absolute inset-0 flex items-center">
            <span className="w-full border-t border-white/5" />
          </div>
          <div className="relative flex justify-center text-xs uppercase">
            <span className="bg-transparent px-2 text-white/20 font-bold tracking-widest">Or scale with</span>
          </div>
        </div>

        <Button variant="outline" className="w-full rounded-xl h-12 border-white/5 hover:bg-white/5 transition-colors">
          <Github className="mr-2 h-4 w-4" />
          GitHub Workspace
        </Button>
      </CardContent>
      <CardFooter className="justify-center border-t border-white/5 pt-6 mt-2">
        <p className="text-sm text-white/40">
          Already have a console?{" "}
          <Link href="/login" className="text-white font-bold hover:text-primary transition-colors underline-offset-4 hover:underline">
            Log in
          </Link>
        </p>
      </CardFooter>
    </Card>
  )
}
