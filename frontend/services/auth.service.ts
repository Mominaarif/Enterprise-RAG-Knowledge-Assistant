import { apiRequest } from "@/services/api-client";
import type {
  LoginRequest,
  LoginResponse,
  RegisterRequest,
} from "@/types/user";


export const authService = {
  async login(payload: LoginRequest): Promise<LoginResponse> {
    return apiRequest<LoginResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  async register(payload: RegisterRequest): Promise<LoginResponse> {
    return apiRequest<LoginResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  logout(): void {
    // Session clearing is handled by the auth store.
  },
};