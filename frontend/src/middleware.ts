import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/request'

export function middleware(request: NextRequest) {
  // Get the access token from the cookies (usually safer than localStorage for middleware)
  // However, since we are using client-side auth state, we can also check for a cookie
  // set during login. For this scaffold, we'll check a 'logged_in' flag.
  
  const isLoggedIn = request.cookies.get('logged_in')?.value === 'true'
  const isAuthPage = request.nextUrl.pathname.startsWith('/login') || 
                     request.nextUrl.pathname.startsWith('/signup')
  
  const isDashboardPage = request.nextUrl.pathname.startsWith('/dashboard')

  // If trying to access dashboard while not logged in -> redirect to login
  if (isDashboardPage && !isLoggedIn) {
    return NextResponse.redirect(new URL('/login', request.url))
  }

  // If already logged in and trying to access login/signup -> redirect to dashboard
  if (isAuthPage && isLoggedIn) {
    return NextResponse.redirect(new URL('/dashboard', request.url))
  }

  return NextResponse.next()
}

export const config = {
  matcher: ['/dashboard/:path*', '/login', '/signup'],
}
