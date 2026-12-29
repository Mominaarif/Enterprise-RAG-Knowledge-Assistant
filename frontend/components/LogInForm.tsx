
"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { authService } from "@/services/auth.service";
import { ApiError } from "@/services/api-client";
import { saveAuthSession } from "@/stores/auth.store";

export default function LogInForm() {
  const router = useRouter();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [errors, setErrors] = useState<{
    email?: string;
    password?: string;
    general?: string;
  }>({});
  const [isLoading, setIsLoading] = useState(false);

  const validateForm = () => {
    const nextErrors: typeof errors = {};

    if (!email.trim()) {
      nextErrors.email = "Work email is required.";
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) {
      nextErrors.email = "Enter a valid email address.";
    }

    if (!password) {
      nextErrors.password = "Password is required.";
    }

    setErrors(nextErrors);
    return Object.keys(nextErrors).length === 0;
  };

  const handleLogin = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setErrors({});

    if (!validateForm()) return;

    setIsLoading(true);

    try {
      const response = await authService.login({
        email: email.trim(),
        password,
      });

      if (!response.access_token || !response.user?.id) {
        throw new Error("Invalid authentication response from server.");
      }

      if (!response.user.is_active) {
        throw new Error("Your account is inactive. Contact your administrator.");
      }

      saveAuthSession(response);

      router.replace("/dashboard");
    } catch (error) {
      const message =
        error instanceof ApiError
          ? error.message
          : error instanceof Error
            ? error.message
            : "Unable to sign in. Please try again.";

      setErrors({ general: message });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#f8f7fc] flex flex-col justify-between text-slate-900">

      {/* Header */}
      {/* <header className="w-full max-w-5xl mx-auto px-6 pt-8 flex items-center justify-between">
        <Link href="/login" className="flex items-center gap-2.5">
          <div className="h-9 w-9 rounded-lg bg-[#073cae] text-white flex items-center justify-center">
            <svg viewBox="0 0 24 24" fill="none" className="w-5 h-5" stroke="currentColor" strokeWidth="1.8">
              <path d="M4 5.5c3-1 5.5-.5 8 1.5v13c-2.5-2-5-2.5-8-1.5z" />
              <path d="M20 5.5c-3-1-5.5-.5-8 1.5v13c2.5-2 5-2.5 8-1.5z" />
            </svg>
          </div>
          <div>
            <p className="text-sm font-semibold leading-tight">Vellum</p>
            <p className="text-xs text-slate-600">Enterprise RAG</p>
          </div>
        </Link>

        <a
          href="mailto:support@your-domain.com"
          className="text-xs text-slate-600 hover:text-[#073cae]"
        >
          ? IT support
        </a>
      </header> */}

      {/* Login Card */}
      <main className="flex-1 flex items-center justify-center px-4 py-10">
        <div className="w-full max-w-md bg-white border border-slate-300 rounded-2xl p-7 sm:p-8">

          <h1 className="text-2xl font-semibold tracking-tight">
            Sign in to Vellum
          </h1>

          <p className="mt-1 text-sm text-slate-600 font-serif leading-relaxed">
            Access your organization&apos;s knowledge workspaces and cited
            document library.
          </p>

          {errors.general && (
            <div
              role="alert"
              className="mt-4 p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700"
            >
              {errors.general}
            </div>
          )}

          <form onSubmit={handleLogin} className="mt-6 space-y-4" noValidate>

            {/* Email */}
            <div>
              <label htmlFor="email" className="block text-xs font-semibold mb-1.5">
                Work email
              </label>

              <div className="relative">
                <span className="absolute inset-y-0 left-3 flex items-center text-slate-500">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" className="w-4 h-4">
                    <rect x="2" y="4" width="20" height="16" rx="2" />
                    <path d="m22 7-10 6L2 7" />
                  </svg>
                </span>

                <input
                  id="email"
                  type="email"
                  autoComplete="username"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="name@organization.com"
                  className={`w-full pl-9 pr-3 py-2.5 text-sm rounded-lg border focus:outline-none focus:ring-2 ${
                    errors.email
                      ? "border-red-400 focus:ring-red-200"
                      : "border-slate-300 focus:border-[#073cae] focus:ring-blue-100"
                  }`}
                />
              </div>

              {errors.email && (
                <p className="mt-1 text-xs text-red-600">{errors.email}</p>
              )}
            </div>

            {/* Password */}
            <div>
              <div className="flex justify-between items-center mb-1.5">
                <label htmlFor="password" className="text-xs font-semibold">
                  Password
                </label>

                <Link
                  href="/forgot-password"
                  className="text-xs font-medium text-[#073cae] hover:underline"
                >
                  Forgot password?
                </Link>
              </div>

              <div className="relative">
                <span className="absolute inset-y-0 left-3 flex items-center text-slate-500">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" className="w-4 h-4">
                    <rect x="3" y="11" width="18" height="11" rx="2" />
                    <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                  </svg>
                </span>

                <input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  autoComplete="current-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  className={`w-full pl-9 pr-11 py-2.5 text-sm rounded-lg border focus:outline-none focus:ring-2 ${
                    errors.password
                      ? "border-red-400 focus:ring-red-200"
                      : "border-slate-300 focus:border-[#073cae] focus:ring-blue-100"
                  }`}
                />

                <button
                  type="button"
                  onClick={() => setShowPassword((value) => !value)}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  className="absolute inset-y-0 right-3 flex items-center text-slate-500"
                >
                  {showPassword ? (
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" viewBox="0 0 24 24">
                      <path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z" />
                      <circle cx="12" cy="12" r="3" />
                    </svg>
                  ) : (
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" viewBox="0 0 24 24">
                      <path d="M9.88 9.88a3 3 0 1 0 4.24 4.24" />
                      <path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c7 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68" />
                      <path d="M6.61 6.61A13.526 13.526 0 0 0 2 12s3 7 10 7a9.74 9.74 0 0 0 5.39-1.61" />
                      <line x1="2" x2="22" y1="2" y2="22" />
                    </svg>
                  )}
                </button>
              </div>

              {errors.password && (
                <p className="mt-1 text-xs text-red-600">{errors.password}</p>
              )}
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={isLoading}
              className="w-full py-2.5 rounded-full bg-[#073cae] hover:bg-[#052e8d] text-white text-sm font-medium transition disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {isLoading ? "Signing in..." : "Sign in to Vellum"}
            </button>
          </form>

          {/* SSO */}
          <div className="relative my-6">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-slate-300" />
            </div>
            <div className="relative flex justify-center text-xs">
              <span className="bg-white px-3 text-slate-600">
                or continue with SSO
              </span>
            </div>
          </div>

          <div className="space-y-2">
            <button
              type="button"
              disabled
              title="Okta SSO has not been configured yet."
              className="w-full py-2.5 rounded-full border border-slate-300 text-sm text-slate-500 opacity-60 cursor-not-allowed"
            >
              Continue with Okta SSO · Coming soon
            </button>

            <button
              type="button"
              disabled
              title="Google Workspace SSO has not been configured yet."
              className="w-full py-2.5 rounded-full border border-slate-300 text-sm text-slate-500 opacity-60 cursor-not-allowed"
            >
              Continue with Google Workspace · Coming soon
            </button>
          </div>

          <div className="border-t border-slate-200 mt-6 pt-5 text-center">
            <p className="text-xs text-slate-600 font-serif">
              New to your organization&apos;s workspace?{" "}
              <Link
                href="/register"
                className="font-sans font-semibold text-[#073cae] hover:underline"
              >
                Create an account
              </Link>
            </p>
          </div>
        </div>
      </main>

      {/* Compliance Footer */}
      {/* <footer className="w-full max-w-5xl mx-auto px-6 py-4 flex flex-col sm:flex-row justify-between items-center gap-2 text-[11px] text-slate-500">
        <span>♙ SOC 2 Type II · AES-256 encrypted tenant isolation</span>
        <span className="font-mono">Vellum v4.2</span>
      </footer> */}
    </div>
  );
}
