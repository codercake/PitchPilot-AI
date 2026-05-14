"use client"

import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import * as z from "zod"
import Link from "next/link"
import { useAuth } from "@/hooks/use-auth"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Card, CardContent, CardHeader, CardTitle, CardDescription, CardFooter } from "@/components/ui/card"
import { Loader2, ArrowRight, Github } from "lucide-react"

const loginSchema = z.object({
  email: z.string().email("Invalid email address"),
  password: z.string().min(8, "Password must be at least 8 characters"),
})

type LoginFormValues = z.infer<typeof loginSchema>

export default function LoginPage() {
  const { login } = useAuth()
  
  const { register, handleSubmit, formState: { errors } } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
  })

  const onSubmit = (data: LoginFormValues) => {
    const formData = new FormData()
    formData.append("username", data.email)
    formData.append("password", data.password)
    login.mutate(formData)
  }

  return (
    <Card className="border-white/10 bg-white/[0.02] backdrop-blur-3xl shadow-[0_0_50px_rgba(0,0,0,0.5)]">
      <CardHeader className="text-center space-y-2 pb-8">
        <CardTitle className="text-3xl font-bold  tracking-tighter text-white">Welcome back</CardTitle>
        <CardDescription className="text-white/40">Enter your credentials to access your console.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="email" className="text-white/50 text-[11px] uppercase tracking-wider font-bold">Email Address</Label>
            <Input 
              id="email" 
              type="email" 
              placeholder="name@company.com" 
              className="bg-white/5 border-white/10 text-white rounded-xl h-11 focus:ring-primary/50" 
              {...register("email")} 
            />
            {errors.email && <p className="text-xs text-red-500 font-medium">{errors.email.message}</p>}
          </div>
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <Label htmlFor="password" className="text-white/50 text-[11px] uppercase tracking-wider font-bold">Password</Label>
              <Link href="#" className="text-[11px] text-primary hover:underline">Forgot password?</Link>
            </div>
            <Input 
              id="password" 
              type="password" 
              className="bg-white/5 border-white/10 text-white rounded-xl h-11 focus:ring-primary/50" 
              {...register("password")} 
            />
            {errors.password && <p className="text-xs text-red-500 font-medium">{errors.password.message}</p>}
          </div>
          <Button type="submit" className="w-full rounded-xl h-12 mt-4 font-bold" disabled={login.isPending}>
            {login.isPending ? <Loader2 className="animate-spin h-5 w-5" /> : "Sign In to Console"}
          </Button>
        </form>

        <div className="relative">
          <div className="absolute inset-0 flex items-center">
            <span className="w-full border-t border-white/5" />
          </div>
          <div className="relative flex justify-center text-xs uppercase">
            <span className="bg-transparent px-2 text-white/20 font-bold tracking-widest">Or continue with</span>
          </div>
        </div>

        <Button variant="outline" className="w-full rounded-xl h-12 border-white/5 hover:bg-white/5 transition-colors">
          <Github className="mr-2 h-4 w-4" />
          GitHub Account
        </Button>
      </CardContent>
      <CardFooter className="justify-center border-t border-white/5 pt-6 mt-2">
        <p className="text-sm text-white/40">
          Don't have an account?{" "}
          <Link href="/signup" className="text-white font-bold hover:text-primary transition-colors underline-offset-4 hover:underline">
            Create one for free
          </Link>
        </p>
      </CardFooter>
    </Card>
  )
}
