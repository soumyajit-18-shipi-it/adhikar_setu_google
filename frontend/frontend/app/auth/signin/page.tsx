'use client';

import { signIn } from 'next-auth/react';
import { ArrowRight, Building2, ShieldCheck, Sparkles } from 'lucide-react';
import { Button } from '@/components/ui/button';

export default function SignInPage() {
  const callbackUrl = '/profile';

  const handleSignIn = () => {
    console.info('[auth] starting Google sign-in', {
      callbackUrl,
      nextAuthUrl: process.env.NEXT_PUBLIC_NEXTAUTH_URL || process.env.NEXTAUTH_URL || null,
      apiUrl: process.env.NEXT_PUBLIC_API_URL || process.env.NEXT_PUBLIC_API_BASE_URL || null,
    });
    signIn('google', { callbackUrl });
  };

  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top,_#103a7a,_#081122_72%)] text-white">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="flex items-center gap-2 text-sm text-white/70 mb-12">
          <div className="w-9 h-9 rounded-xl bg-[hsl(43,90%,48%)] flex items-center justify-center text-[hsl(215,80%,15%)]">
            <Building2 size={18} />
          </div>
          <div>
            <div className="font-semibold text-white">Adhikar Setu</div>
            <div className="text-xs uppercase tracking-[0.24em] text-white/50">AI-powered government benefit discovery</div>
          </div>
        </div>

        <div className="grid lg:grid-cols-2 gap-10 items-center">
          <div className="space-y-6 max-w-2xl">
            <div className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/5 px-4 py-2 text-sm text-white/80 backdrop-blur-sm">
              <Sparkles size={14} className="text-[hsl(43,90%,58%)]" />
              Secure Google sign-in required
            </div>
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-semibold leading-tight tracking-tight">
              Discover the scheme benefits your business is missing.
            </h1>
            <p className="text-lg text-white/70 leading-relaxed max-w-xl">
              Sign in with your Google account to create a protected MSME workspace, persist eligibility results, and access reports across sessions.
            </p>

            <div className="grid sm:grid-cols-2 gap-4 pt-4">
              <div className="rounded-2xl border border-white/10 bg-white/6 p-5 backdrop-blur-sm">
                <ShieldCheck className="text-[hsl(43,90%,58%)] mb-3" size={22} />
                <div className="font-semibold mb-1">Protected workspace</div>
                <p className="text-sm text-white/60">Your profile, results, and uploaded documents are stored per authenticated account.</p>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/6 p-5 backdrop-blur-sm">
                <Building2 className="text-[hsl(43,90%,58%)] mb-3" size={22} />
                <div className="font-semibold mb-1">Policy-grade analytics</div>
                <p className="text-sm text-white/60">Match schemes, calculate losses, and review district exclusion insights in one place.</p>
              </div>
            </div>
          </div>

          <div className="lg:justify-self-end w-full max-w-md">
            <div className="rounded-3xl border border-white/10 bg-white/10 backdrop-blur-xl shadow-2xl p-8">
              <div className="space-y-3 mb-8">
                <div className="text-sm uppercase tracking-[0.22em] text-white/50">Continue with Google</div>
                <h2 className="text-3xl font-semibold">Welcome back</h2>
                <p className="text-white/70 text-sm leading-relaxed">
                  One sign-in unlocks your dashboard, calculator, rejection explainer, and policy workspace.
                </p>
              </div>

              <Button
                type="button"
                onClick={handleSignIn}
                className="w-full h-12 bg-[hsl(43,90%,48%)] hover:bg-[hsl(43,90%,42%)] text-[hsl(215,80%,15%)] font-semibold gap-2"
              >
                Continue with Google
                <ArrowRight size={18} />
              </Button>

              <p className="text-xs text-white/45 mt-4 leading-relaxed">
                Google OAuth credentials are required through environment variables. Protected pages redirect here automatically when you are not signed in.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
