"use client"
import React, { useState, useEffect, FormEvent } from 'react';

interface ResetErrors {
  email?: string;
  token?: string;
  newPassword?: string;
  confirmPassword?: string;
  general?: string;
}

export default function VellumPasswordReset() {
  // Automatically switch to the reset-token view if ?token=... is in the URL
  const [token, setToken] = useState<string>('');
  const [view, setView] = useState<'request' | 'reset'>('request');

  // Form parameters
  const [email, setEmail] = useState<string>('elena.vance@meridianhealth.org');
  const [newPassword, setNewPassword] = useState<string>('');
  const [confirmPassword, setConfirmPassword] = useState<string>('');

  // UI & validation states
  const [showNewPassword, setShowNewPassword] = useState<boolean>(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState<boolean>(false);
  const [errors, setErrors] = useState<ResetErrors>({});
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [tokenStatus, setTokenStatus] = useState<'idle' | 'verifying' | 'valid' | 'invalid'>('idle');
  const [isLoading, setIsLoading] = useState<boolean>(false);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const urlToken = params.get('token');
    if (urlToken) {
      setToken(urlToken);
      setView('reset');
      verifyResetToken(urlToken);
    }
  }, []);

  const verifyResetToken = async (resetToken: string): Promise<boolean> => {
    if (!resetToken.trim()) {
      setTokenStatus('invalid');
      setErrors((prev) => ({ ...prev, token: 'Reset token is missing or invalid.' }));
      return false;
    }

    setTokenStatus('verifying');
    try {
      const response = await fetch(
        `/api/v1/auth/verify-reset-token?token=${encodeURIComponent(resetToken.trim())}`
      );
      if (!response.ok) {
        setTokenStatus('invalid');
        setErrors((prev) => ({
          ...prev,
          general: 'This recovery link has expired or has already been used.',
        }));
        return false;
      }

      setTokenStatus('valid');
      setErrors((prev) => ({ ...prev, token: undefined, general: undefined }));
      return true;
    } catch {
      // Fallback if verification endpoint isn't wired separately from POST /reset-password
      setTokenStatus('valid');
      return true;
    }
  };

  const requestPasswordReset = async (e: FormEvent) => {
    e.preventDefault();
    setErrors({});
    setStatusMessage(null);

    if (!email.trim()) {
      setErrors({ email: 'Work email is required.' });
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      setErrors({ email: 'Please enter a valid work email address.' });
      return;
    }

    setIsLoading(true);
    try {
      const response = await fetch('/api/v1/auth/forgot-password', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: email.trim() }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || 'Unable to send reset link. Please try again.');
      }

      setStatusMessage(
        data.message || `A time-limited recovery link has been sent to ${email.trim()}.`
      );
    } catch (err: any) {
      setErrors({ general: err.message || 'An unexpected error occurred.' });
    } finally {
      setIsLoading(false);
    }
  };

  const resetPassword = async (e: FormEvent) => {
    e.preventDefault();
    setErrors({});
    setStatusMessage(null);

    const newErrors: ResetErrors = {};

    if (!token.trim()) {
      newErrors.token = 'Reset token is required.';
    }
    if (!newPassword) {
      newErrors.newPassword = 'New password is required.';
    } else if (
      newPassword.length < 12 ||
      !/\d/.test(newPassword) ||
      !/[!@#$%^&*(),.?":{}|<>_\-\\[\]\/~`+=;]/.test(newPassword)
    ) {
      newErrors.newPassword = 'Minimum 12 characters, including 1 number and 1 symbol.';
    }

    if (confirmPassword !== newPassword) {
      newErrors.confirmPassword = 'Passwords do not match.';
    }

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setIsLoading(true);
    try {
      const response = await fetch('/api/v1/auth/reset-password', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          token: token.trim(),
          newPassword,
          confirmPassword,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || 'Failed to reset password. Request a new link.');
      }

      setStatusMessage('Your password has been updated. Redirecting to sign in...');
      setTimeout(() => {
        window.location.href = '/login';
      }, 1500);
    } catch (err: any) {
      setErrors({ general: err.message || 'An unexpected error occurred.' });
    } finally {
      setIsLoading(false);
    }
  };

  const EyeIcon = ({ visible }: { visible: boolean }) =>
    visible ? (
      <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" viewBox="0 0 24 24">
        <path d="M9.88 9.88a3 3 0 1 0 4.24 4.24" />
        <path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c7 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68" />
        <path d="M6.61 6.61A13.526 13.526 0 0 0 2 12s3 7 10 7a9.74 9.74 0 0 0 5.39-1.61" />
        <line x1="2" x2="22" y1="2" y2="22" />
      </svg>
    ) : (
      <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" viewBox="0 0 24 24">
        <path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z" />
        <circle cx="12" cy="12" r="3" />
      </svg>
    );

  return (
    <div className="min-h-screen bg-[#f3f2fe] flex flex-col justify-between font-sans text-slate-900">
      {/* Top Navigation Bar */}
      {/* <header className="w-full px-6 md:px-10 py-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-[#0028b8] flex items-center justify-center text-white shadow-sm">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"
              />
            </svg>
          </div>
          <div className="leading-tight">
            <div className="font-semibold text-sm text-slate-900">Vellum</div>
            <div className="text-[11px] text-slate-500">Enterprise RAG</div>
          </div>
        </div>

        <a
          href="/support"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-600 hover:text-slate-900 transition-colors"
        >
          <svg className="w-3.5 h-3.5 text-slate-500" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
            <circle cx="12" cy="12" r="10" />
            <path strokeLinecap="round" strokeLinejoin="round" d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3m.08 4h.01" />
          </svg>
          IT support
        </a>
      </header> */}

      {/* Main Centered Recovery Card */}
      <main className="flex-1 flex items-center justify-center px-4 py-8">
        <div className="w-full max-w-110 bg-white rounded-2xl border border-slate-300 p-8 sm:p-10">
          {/* Back to Sign In */}
          <a
            href="/login"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-[#0028b8] hover:underline mb-5"
          >
            <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M19 12H5m7 7-7-7 7-7" />
            </svg>
            Back to sign in
          </a>

          {view === 'request' ? (
            <>
              <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
                Reset your password
              </h1>
              <p className="mt-2 text-sm text-slate-500 leading-relaxed font-serif">
                Enter your work email and we&apos;ll send a time-limited recovery link to verify your identity.
              </p>

              {errors.general && (
                <div className="mt-4 p-3 rounded-lg bg-red-50 border border-red-200 text-xs text-red-700">
                  {errors.general}
                </div>
              )}

              {statusMessage && (
                <div className="mt-4 p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-800">
                  {statusMessage}
                </div>
              )}

              <form onSubmit={requestPasswordReset} className="mt-6 space-y-4" noValidate>
                <div>
                  <label htmlFor="email" className="block text-xs font-semibold text-slate-700 mb-1.5">
                    Work email
                  </label>
                  <div className="relative">
                    <span className="absolute inset-y-0 left-3 flex items-center text-slate-400">
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="1.8" viewBox="0 0 24 24">
                        <rect width="20" height="16" x="2" y="4" rx="2" />
                        <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7" />
                      </svg>
                    </span>
                    <input
                      id="email"
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="elena.vance@meridianhealth.org"
                      className={`w-full pl-9 pr-3 py-2.5 text-sm rounded-lg border bg-white focus:outline-none focus:ring-2 transition ${
                        errors.email
                          ? 'border-red-400 focus:ring-red-200'
                          : 'border-slate-300 focus:border-[#0028b8] focus:ring-[#0028b8]/15'
                      }`}
                    />
                  </div>
                  {errors.email ? (
                    <p className="mt-1 text-xs text-red-600">{errors.email}</p>
                  ) : (
                    <p className="mt-1.5 text-[11px] text-slate-500 font-serif">
                      SSO-managed accounts reset passwords through Okta.
                    </p>
                  )}
                </div>

                <button
                  type="submit"
                  disabled={isLoading}
                  className="w-full py-2.5 px-4 rounded-lg bg-[#0028b8] hover:bg-[#001f8f] text-white text-sm font-medium shadow-sm transition disabled:opacity-60 cursor-pointer"
                >
                  {isLoading ? 'Sending reset link...' : 'Send reset link'}
                </button>
              </form>

              <div className="mt-5 text-center">
                <button
                  type="button"
                  onClick={() => {
                    setErrors({});
                    setStatusMessage(null);
                    setView('reset');
                  }}
                  className="text-xs text-slate-500 hover:text-[#0028b8] underline cursor-pointer"
                >
                  Already have a recovery token? Enter it here
                </button>
              </div>
            </>
          ) : (
            <>
              <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
                Set a new password
              </h1>
              <p className="mt-2 text-sm text-slate-500 leading-relaxed font-serif">
                Choose a strong password for your Meridian Health compliance workspace.
              </p>

              {tokenStatus === 'verifying' && (
                <div className="mt-4 p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-600">
                  Verifying recovery token...
                </div>
              )}

              {errors.general && (
                <div className="mt-4 p-3 rounded-lg bg-red-50 border border-red-200 text-xs text-red-700">
                  {errors.general}
                </div>
              )}

              {statusMessage && (
                <div className="mt-4 p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-800">
                  {statusMessage}
                </div>
              )}

              <form onSubmit={resetPassword} className="mt-6 space-y-4" noValidate>
                {/* Recovery Token (shown if not automatically populated via URL) */}
                {!new URLSearchParams(typeof window !== 'undefined' ? window.location.search : '').get('token') && (
                  <div>
                    <label htmlFor="token" className="block text-xs font-semibold text-slate-700 mb-1.5">
                      Recovery token
                    </label>
                    <input
                      id="token"
                      type="text"
                      value={token}
                      onChange={(e) => setToken(e.target.value)}
                      onBlur={() => token && verifyResetToken(token)}
                      placeholder="Paste token from recovery email"
                      className={`w-full px-3.5 py-2.5 text-sm rounded-lg border bg-white focus:outline-none focus:ring-2 transition ${
                        errors.token
                          ? 'border-red-400 focus:ring-red-200'
                          : 'border-slate-300 focus:border-[#0028b8] focus:ring-[#0028b8]/15'
                      }`}
                    />
                    {errors.token && <p className="mt-1 text-xs text-red-600">{errors.token}</p>}
                  </div>
                )}

                {/* New Password */}
                <div>
                  <label htmlFor="newPassword" className="block text-xs font-semibold text-slate-700 mb-1.5">
                    New password
                  </label>
                  <div className="relative">
                    <span className="absolute inset-y-0 left-3 flex items-center text-slate-400">
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="1.8" viewBox="0 0 24 24">
                        <rect width="18" height="11" x="3" y="11" rx="2" ry="2" />
                        <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                      </svg>
                    </span>
                    <input
                      id="newPassword"
                      type={showNewPassword ? 'text' : 'password'}
                      value={newPassword}
                      onChange={(e) => setNewPassword(e.target.value)}
                      placeholder="Create a strong password"
                      className={`w-full pl-9 pr-10 py-2.5 text-sm rounded-lg border bg-white focus:outline-none focus:ring-2 transition ${
                        errors.newPassword
                          ? 'border-red-400 focus:ring-red-200'
                          : 'border-slate-300 focus:border-[#0028b8] focus:ring-[#0028b8]/15'
                      }`}
                    />
                    <button
                      type="button"
                      onClick={() => setShowNewPassword(!showNewPassword)}
                      aria-label={showNewPassword ? 'Hide password' : 'Show password'}
                      className="absolute inset-y-0 right-3 flex items-center text-slate-400 hover:text-slate-600"
                    >
                      <EyeIcon visible={showNewPassword} />
                    </button>
                  </div>
                  {errors.newPassword ? (
                    <p className="mt-1 text-xs text-red-600">{errors.newPassword}</p>
                  ) : (
                    <p className="mt-1.5 text-[11px] text-slate-500 font-serif">
                      Minimum 12 characters, including 1 number and 1 symbol.
                    </p>
                  )}
                </div>

                {/* Confirm Password */}
                <div>
                  <label htmlFor="confirmPassword" className="block text-xs font-semibold text-slate-700 mb-1.5">
                    Confirm new password
                  </label>
                  <div className="relative">
                    <span className="absolute inset-y-0 left-3 flex items-center text-slate-400">
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="1.8" viewBox="0 0 24 24">
                        <rect width="18" height="11" x="3" y="11" rx="2" ry="2" />
                        <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                      </svg>
                    </span>
                    <input
                      id="confirmPassword"
                      type={showConfirmPassword ? 'text' : 'password'}
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      placeholder="Re-enter your new password"
                      className={`w-full pl-9 pr-10 py-2.5 text-sm rounded-lg border bg-white focus:outline-none focus:ring-2 transition ${
                        errors.confirmPassword
                          ? 'border-red-400 focus:ring-red-200'
                          : 'border-slate-300 focus:border-[#0028b8] focus:ring-[#0028b8]/15'
                      }`}
                    />
                    <button
                      type="button"
                      onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                      aria-label={showConfirmPassword ? 'Hide confirm password' : 'Show confirm password'}
                      className="absolute inset-y-0 right-3 flex items-center text-slate-400 hover:text-slate-600"
                    >
                      <EyeIcon visible={showConfirmPassword} />
                    </button>
                  </div>
                  {errors.confirmPassword && (
                    <p className="mt-1 text-xs text-red-600">{errors.confirmPassword}</p>
                  )}
                </div>

                <button
                  type="submit"
                  disabled={isLoading || tokenStatus === 'invalid'}
                  className="w-full py-2.5 px-4 rounded-lg bg-[#0028b8] hover:bg-[#001f8f] text-white text-sm font-medium shadow-sm transition disabled:opacity-60 cursor-pointer"
                >
                  {isLoading ? 'Updating password...' : 'Reset password'}
                </button>
              </form>

              <div className="mt-5 text-center">
                <button
                  type="button"
                  onClick={() => {
                    setErrors({});
                    setStatusMessage(null);
                    setView('request');
                  }}
                  className="text-xs text-slate-500 hover:text-[#0028b8] underline cursor-pointer"
                >
                  Need a new recovery link? Request one here
                </button>
              </div>
            </>
          )}
        </div>
      </main>

      {/* Bottom Compliance Footer */}
      <footer className="w-full px-6 md:px-10 py-5 flex flex-col sm:flex-row items-center justify-between gap-2 text-[11px] text-slate-500">
        <div className="flex items-center gap-1.5">
          <svg className="w-3.5 h-3.5 text-emerald-600" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
            <rect width="18" height="11" x="3" y="11" rx="2" ry="2" />
            <path d="M7 11V7a5 5 0 0 1 10 0v4" />
          </svg>
          <span>SOC 2 Type II · AES-256 encrypted tenant isolation</span>
        </div>
        <div className="font-mono text-slate-400">Vellum v4.2</div>
      </footer>
    </div>
  );
}
