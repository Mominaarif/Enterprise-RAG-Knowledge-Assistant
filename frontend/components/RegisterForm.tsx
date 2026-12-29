
"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";

import { authService } from "@/services/auth.service";
import { saveAuthSession } from "@/stores/auth.store";

interface FormErrors {
  full_name?: string;
  email?: string;
  organization_name?: string;
  password?: string;
  confirm_password?: string;
  general?: string;
}

export default function RegisterForm() {
  const router = useRouter();

  // Form fields
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [organizationName, setOrganizationName] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  // UI states
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [errors, setErrors] = useState<FormErrors>({});

  // Password validation
  const validatePassword = (value: string): string | undefined => {
    if (!value) return "Password is required.";

    if (value.length < 12) {
      return "Password must contain at least 12 characters.";
    }

    if (!/[A-Z]/.test(value)) {
      return "Include at least one uppercase letter.";
    }

    if (!/[a-z]/.test(value)) {
      return "Include at least one lowercase letter.";
    }

    if (!/[0-9]/.test(value)) {
      return "Include at least one number.";
    }

    if (!/[^A-Za-z0-9]/.test(value)) {
      return "Include at least one special character.";
    }

    return undefined;
  };

  // Form validation
  const validateForm = (): boolean => {
    const newErrors: FormErrors = {};

    if (!fullName.trim()) {
      newErrors.full_name = "Full name is required.";
    } else if (fullName.trim().length < 2) {
      newErrors.full_name = "Enter your full name.";
    }

    if (!email.trim()) {
      newErrors.email = "Work email is required.";
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) {
      newErrors.email = "Enter a valid email address.";
    }

    if (!organizationName.trim()) {
      newErrors.organization_name = "Organization name is required.";
    }

    const passwordError = validatePassword(password);

    if (passwordError) {
      newErrors.password = passwordError;
    }

    if (!confirmPassword) {
      newErrors.confirm_password = "Please confirm your password.";
    } else if (password !== confirmPassword) {
      newErrors.confirm_password = "Passwords do not match.";
    }

    setErrors(newErrors);

    return Object.keys(newErrors).length === 0;
  };

  // Registration handler
  const handleRegister = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (isLoading) return;

    setErrors({});

    if (!validateForm()) return;

    setIsLoading(true);

    try {
      const response = await authService.register({
        full_name: fullName.trim(),
        email: email.trim().toLowerCase(),
        password,
        organization_name: organizationName.trim(),
      });

      if (!response.access_token || !response.user?.id) {
        throw new Error("Invalid authentication response from server.");
      }

      if (!response.user.is_active) {
        throw new Error("Your account is inactive.");
      }

      // Save JWT and user/organization details
      saveAuthSession(response);

      // Redirect to dashboard
      router.replace("/dashboard");
    } catch (error: unknown) {
      const message =
        error instanceof Error
          ? error.message
          : "Unable to create your account. Please try again.";

      setErrors({ general: message });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#f8f7fc] flex flex-col justify-between text-slate-900">

      {/* Header */}
      <header className="w-full max-w-5xl mx-auto px-6 pt-8 flex items-center justify-between">
        <Link href="/register" className="flex items-center gap-2.5">
          <div className="h-9 w-9 rounded-lg bg-[#073cae] text-white flex items-center justify-center">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              className="w-5 h-5"
              stroke="currentColor"
              strokeWidth="1.8"
            >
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
          IT support
        </a>
      </header>

      {/* Registration Form */}
      <main className="flex-1 flex items-center justify-center px-4 py-10">
        <div className="w-full max-w-md bg-white border border-slate-300 rounded-2xl p-7 sm:p-8">

          <h1 className="text-2xl font-semibold tracking-tight">
            Create your account
          </h1>

          <p className="mt-1 text-sm text-slate-600 font-serif leading-relaxed">
            Join your organization&apos;s knowledge workspace to query
            indexed policies and documents.
          </p>

          {/* General Error */}
          {errors.general && (
            <div
              role="alert"
              className="mt-4 p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700"
            >
              {errors.general}
            </div>
          )}

          <form
            onSubmit={handleRegister}
            className="mt-6 space-y-4"
            noValidate
          >

            {/* Full Name */}
            <div>
              <label
                htmlFor="fullName"
                className="block text-xs font-semibold mb-1.5"
              >
                Full name
              </label>

              <input
                id="fullName"
                type="text"
                autoComplete="name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Enter your full name"
                className={`w-full px-3.5 py-2.5 text-sm rounded-lg border focus:outline-none focus:ring-2 ${
                  errors.full_name
                    ? "border-red-400 focus:ring-red-200"
                    : "border-slate-300 focus:border-[#073cae] focus:ring-blue-100"
                }`}
              />

              {errors.full_name && (
                <p className="mt-1 text-xs text-red-600">
                  {errors.full_name}
                </p>
              )}
            </div>

            {/* Work Email */}
            <div>
              <label
                htmlFor="email"
                className="block text-xs font-semibold mb-1.5"
              >
                Work email
              </label>

              <input
                id="email"
                type="email"
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@organization.com"
                className={`w-full px-3.5 py-2.5 text-sm rounded-lg border focus:outline-none focus:ring-2 ${
                  errors.email
                    ? "border-red-400 focus:ring-red-200"
                    : "border-slate-300 focus:border-[#073cae] focus:ring-blue-100"
                }`}
              />

              {errors.email && (
                <p className="mt-1 text-xs text-red-600">
                  {errors.email}
                </p>
              )}
            </div>

            {/* Organization */}
            <div>
              <label
                htmlFor="organizationName"
                className="block text-xs font-semibold mb-1.5"
              >
                Organization name
              </label>

              <input
                id="organizationName"
                type="text"
                autoComplete="organization"
                value={organizationName}
                onChange={(e) => setOrganizationName(e.target.value)}
                placeholder="e.g. Johnson Group"
                className={`w-full px-3.5 py-2.5 text-sm rounded-lg border focus:outline-none focus:ring-2 ${
                  errors.organization_name
                    ? "border-red-400 focus:ring-red-200"
                    : "border-slate-300 focus:border-[#073cae] focus:ring-blue-100"
                }`}
              />

              {errors.organization_name && (
                <p className="mt-1 text-xs text-red-600">
                  {errors.organization_name}
                </p>
              )}
            </div>

            {/* Password */}
            <div>
              <label
                htmlFor="password"
                className="block text-xs font-semibold mb-1.5"
              >
                Password
              </label>

              <div className="relative">
                <input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  autoComplete="new-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Create a strong password"
                  className={`w-full px-3.5 pr-11 py-2.5 text-sm rounded-lg border focus:outline-none focus:ring-2 ${
                    errors.password
                      ? "border-red-400 focus:ring-red-200"
                      : "border-slate-300 focus:border-[#073cae] focus:ring-blue-100"
                  }`}
                />

                <button
                  type="button"
                  onClick={() => setShowPassword((prev) => !prev)}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  className="absolute inset-y-0 right-3 flex items-center text-slate-500"
                >
                  {showPassword ? (
                    <svg
                      viewBox="0 0 24 24"
                      className="w-5 h-5"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="1.8"
                    >
                      <path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z" />
                      <circle cx="12" cy="12" r="3" />
                    </svg>
                  ) : (
                    <svg
                      viewBox="0 0 24 24"
                      className="w-5 h-5"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="1.8"
                    >
                      <path d="M3 3l18 18" />
                      <path d="M10.6 10.6a2 2 0 0 0 2.8 2.8" />
                      <path d="M9.9 5.2A10.7 10.7 0 0 1 12 5c7 0 10 7 10 7a15 15 0 0 1-3 4" />
                      <path d="M6.2 6.2A15 15 0 0 0 2 12s3 7 10 7c1.4 0 2.7-.3 3.8-.8" />
                    </svg>
                  )}
                </button>
              </div>

              {errors.password ? (
                <p className="mt-1 text-xs text-red-600">
                  {errors.password}
                </p>
              ) : (
                <p className="mt-1.5 text-[11px] text-slate-500 font-serif">
                  Minimum 12 characters, including uppercase, lowercase,
                  number and special character.
                </p>
              )}
            </div>

            {/* Confirm Password */}
            <div>
              <label
                htmlFor="confirmPassword"
                className="block text-xs font-semibold mb-1.5"
              >
                Confirm password
              </label>

              <div className="relative">
                <input
                  id="confirmPassword"
                  type={showConfirmPassword ? "text" : "password"}
                  autoComplete="new-password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder="Re-enter your password"
                  className={`w-full px-3.5 pr-11 py-2.5 text-sm rounded-lg border focus:outline-none focus:ring-2 ${
                    errors.confirm_password
                      ? "border-red-400 focus:ring-red-200"
                      : "border-slate-300 focus:border-[#073cae] focus:ring-blue-100"
                  }`}
                />

                <button
                  type="button"
                  onClick={() =>
                    setShowConfirmPassword((prev) => !prev)
                  }
                  aria-label={
                    showConfirmPassword
                      ? "Hide confirm password"
                      : "Show confirm password"
                  }
                  className="absolute inset-y-0 right-3 flex items-center text-slate-500"
                >
                  {showConfirmPassword ? (
                    <svg
                      viewBox="0 0 24 24"
                      className="w-5 h-5"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="1.8"
                    >
                      <path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z" />
                      <circle cx="12" cy="12" r="3" />
                    </svg>
                  ) : (
                    <svg
                      viewBox="0 0 24 24"
                      className="w-5 h-5"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="1.8"
                    >
                      <path d="M3 3l18 18" />
                      <path d="M10.6 10.6a2 2 0 0 0 2.8 2.8" />
                      <path d="M9.9 5.2A10.7 10.7 0 0 1 12 5c7 0 10 7 10 7a15 15 0 0 1-3 4" />
                      <path d="M6.2 6.2A15 15 0 0 0 2 12s3 7 10 7c1.4 0 2.7-.3 3.8-.8" />
                    </svg>
                  )}
                </button>
              </div>

              {errors.confirm_password && (
                <p className="mt-1 text-xs text-red-600">
                  {errors.confirm_password}
                </p>
              )}

              {!errors.confirm_password &&
                confirmPassword &&
                password === confirmPassword && (
                  <p className="mt-1 text-xs text-emerald-600">
                    Passwords match.
                  </p>
                )}
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={isLoading}
              className="w-full py-2.5 px-4 rounded-full bg-[#073cae] hover:bg-[#052e8d] text-white text-sm font-medium transition disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {isLoading ? "Creating account..." : "Create Vellum account"}
            </button>
          </form>

          {/* Divider */}
          <div className="relative my-6">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-slate-300" />
            </div>

            <div className="relative flex justify-center text-xs">
              <span className="bg-white px-3 text-slate-500">
                or
              </span>
            </div>
          </div>

          {/* SSO - not configured */}
          <button
            type="button"
            disabled
            title="SSO integration has not been configured."
            className="w-full py-2.5 px-4 rounded-full border border-slate-300 text-sm text-slate-500 opacity-60 cursor-not-allowed"
          >
            Sign up with Google Workspace · Coming soon
          </button>

          {/* Login Link */}
          <div className="border-t border-slate-200 mt-6 pt-5 text-center">
            <p className="text-xs text-slate-600 font-serif">
              Already have an account?{" "}
              <Link
                href="/login"
                className="font-sans font-semibold text-[#073cae] hover:underline"
              >
                Sign in
              </Link>
            </p>
          </div>

        </div>
      </main>

      {/* Footer */}
      <footer className="w-full max-w-5xl mx-auto px-6 py-4 flex flex-col sm:flex-row justify-between items-center gap-2 text-[11px] text-slate-500">
        <span>
          Secure authentication · Organization-based access
        </span>
        <span className="font-mono">Vellum v4.2</span>
      </footer>

    </div>
  );
}
