"use client"

import { useAuthStore } from "@/stores/use-auth-store"
import { useAuth } from "@/hooks/use-auth"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"
import { Bell, Search, LogOut, User, Settings as SettingsIcon, Command } from "lucide-react"

export default function Topbar() {
  const { user } = useAuthStore()
  const { handleLogout } = useAuth()

  return (
    <header className="h-20 border-b border-white/5 bg-[#080808]/80 backdrop-blur-xl flex items-center justify-between px-8 sticky top-0 z-[40]">
      {/* Search Bar */}
      <div className="relative w-80 hidden md:block">
        <div className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-white/30">
          <Search size={14} />
        </div>
        <input 
          type="text" 
          placeholder="Search anything..." 
          className="w-full bg-white/[0.03] border border-white/5 rounded-xl pl-9 pr-4 py-2 text-xs text-white/80 focus:ring-1 focus:ring-primary/50 outline-none transition-all placeholder:text-white/20"
        />
        <div className="absolute right-3 top-1/2 -translate-y-1/2 flex items-center space-x-1 px-1.5 py-0.5 rounded border border-white/10 bg-white/5">
           <Command size={10} className="text-white/40" />
           <span className="text-[9px] font-bold text-white/40 uppercase">K</span>
        </div>
      </div>

      <div className="flex items-center space-x-6">
        {/* Notifications */}
        <button className="p-2 hover:bg-white/5 rounded-xl transition-colors relative group">
          <Bell className="h-4 w-4 text-white/40 group-hover:text-white/80 transition-colors" />
          <span className="absolute top-2.5 right-2.5 h-1.5 w-1.5 bg-primary rounded-full border border-[#080808]" />
        </button>

        {/* User Profile */}
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <button className="flex items-center space-x-3 p-1 hover:bg-white/5 rounded-2xl transition-all outline-none">
              <Avatar className="h-8 w-8 border border-white/10 p-0.5">
                <AvatarImage src={user?.avatar_url} className="rounded-full" />
                <AvatarFallback className="bg-primary/20 text-primary font-bold text-[10px]">
                  {user?.full_name?.split(" ").map(n => n[0]).join("") || "U"}
                </AvatarFallback>
              </Avatar>
              <div className="hidden lg:block text-left mr-2">
                <p className="text-[12px] font-bold text-white/90 leading-none">{user?.full_name}</p>
                <p className="text-[10px] text-white/30 mt-1 font-mono tracking-tighter uppercase">{user?.role || 'Pro Member'}</p>
              </div>
            </button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-56 bg-[#0c0c0c] border-white/10 shadow-2xl p-2 rounded-2xl">
            <DropdownMenuLabel className="text-xs text-white/50 px-3">My Workspace</DropdownMenuLabel>
            <DropdownMenuSeparator className="bg-white/5" />
            <DropdownMenuItem className="rounded-xl focus:bg-white/5 focus:text-white py-2 px-3">
              <User className="mr-3 h-4 w-4 text-white/30" />
              <span className="text-[13px]">Profile Settings</span>
            </DropdownMenuItem>
            <DropdownMenuItem className="rounded-xl focus:bg-white/5 focus:text-white py-2 px-3">
              <SettingsIcon className="mr-3 h-4 w-4 text-white/30" />
              <span className="text-[13px]">Preferences</span>
            </DropdownMenuItem>
            <DropdownMenuSeparator className="bg-white/5" />
            <DropdownMenuItem onClick={handleLogout} className="rounded-xl focus:bg-red-500/10 focus:text-red-500 py-2 px-3">
              <LogOut className="mr-3 h-4 w-4 text-red-500/50" />
              <span className="text-[13px]">Sign Out</span>
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  )
}
