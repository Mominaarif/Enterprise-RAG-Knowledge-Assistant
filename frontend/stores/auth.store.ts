
import type { AuthSession } from "@/types/user";

const SESSION_KEY = "vellum_auth_session";

export function saveAuthSession(
  response: {
    access_token: string;
    expires_in: number;
    user: AuthSession["user"];
    organization: AuthSession["organization"];
  }
): void {
  if (typeof window === "undefined") return;

  const session: AuthSession = {
    accessToken: response.access_token,
    expiresAt: Date.now() + response.expires_in * 1000,
    user: response.user,
    organization: response.organization,
  };

  sessionStorage.setItem(SESSION_KEY, JSON.stringify(session));
}

export function getAuthSession(): AuthSession | null {
  if (typeof window === "undefined") return null;

  const raw = sessionStorage.getItem(SESSION_KEY);
  if (!raw) return null;

  try {
    const session = JSON.parse(raw) as AuthSession;

    if (!session.accessToken || Date.now() >= session.expiresAt) {
      clearAuthSession();
      return null;
    }

    return session;
  } catch {
    clearAuthSession();
    return null;
  }
}

export function getAccessToken(): string | null {
  return getAuthSession()?.accessToken ?? null;
}

export function clearAuthSession(): void {
  if (typeof window !== "undefined") {
    sessionStorage.removeItem(SESSION_KEY);
  }
}
