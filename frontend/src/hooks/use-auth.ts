import { useMutation } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import apiClient from "@/lib/api-client";
import { useAuthStore } from "@/stores/use-auth-store";
import Cookies from "js-cookie";

export const useAuth = () => {
  const router = useRouter();
  const { setAuth, logout } = useAuthStore();

  const signupMutation = useMutation({
    mutationFn: async (userData: any) => {
      const response = await apiClient.post("/auth/signup", userData);
      return response.data;
    },
    onSuccess: () => {
      router.push("/login?signup=success");
    },
  });

  const loginMutation = useMutation({
    mutationFn: async (credentials: FormData) => {
      const response = await apiClient.post("/auth/login", credentials, {
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
      });
      return response.data;
    },
    onSuccess: async (data) => {
      // Decode JWT to get user ID (very simple decoding for scaffold)
      const base64Url = data.access_token.split('.')[1];
      const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
      const payload = JSON.parse(window.atob(base64));
      
      const user = {
        id: payload.sub,
        email: "user@example.com", // In a real app, this would come from a /me endpoint
        full_name: "Console User",
        role: "user",
      };
      
      setAuth(user, data.access_token, data.refresh_token);
      
      // Set the 'logged_in' cookie for middleware
      Cookies.set("logged_in", "true", { expires: 7 });
      
      router.push("/dashboard");
    },
  });

  return {
    signup: signupMutation,
    login: loginMutation,
    handleLogout: () => {
      Cookies.remove("logged_in");
      logout();
      router.push("/");
    },
  };
};
