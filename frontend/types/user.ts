
export interface AuthUser {
  id: string;
  full_name: string;
  email: string;
  is_active: boolean;
}

export interface AuthOrganization {
  id: string;
  name: string;
  role: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  full_name: string;
  email: string;
  password: string;
  organization_name: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: "bearer";
  expires_in: number;
  user: AuthUser;
  organization: AuthOrganization;
}

export interface AuthSession {
  accessToken: string;
  expiresAt: number;
  user: AuthUser;
  organization: AuthOrganization;
}
