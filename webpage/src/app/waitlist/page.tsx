"use client"
import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { ArrowRight, Check } from 'lucide-react';
import { supabase } from '@/lib/supabase';

export default function WaitlistPage() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);
  const router = useRouter();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const { error: dbError } = await supabase.from('waitlist').insert([{ email }]);
      if (dbError) throw dbError;
      setSuccess(true);
      setTimeout(() => router.push("/thank-you"), 800);
    } catch (err: any) {
      setError(err.message || "Failed to join waitlist.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-[70vh] px-4 relative">
      <div className="absolute inset-0 pointer-events-none -z-10">
        <div className="absolute top-1/3 left-1/4 w-80 h-80 bg-primary/12 rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 right-1/4 w-64 h-64 bg-accent/8 rounded-full blur-3xl" />
      </div>
      <div className="glass rounded-3xl p-10 w-full max-w-md shadow-high">
        <h1 className="text-3xl font-display font-bold text-ink mb-2">Join the Waitlist</h1>
        <p className="text-text-muted mb-8">Be the first to experience bounded, fail-closed AI recovery.</p>
        <form onSubmit={handleSubmit} className="space-y-4">
          <input type="email" id="email" required value={email} onChange={e => setEmail(e.target.value)}
            placeholder="you@company.com"
            className="w-full bg-white/60 border border-white/80 backdrop-blur-sm rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-primary/40 placeholder:text-text-muted" />
          {error && <p className="text-block text-sm">{error}</p>}
          <button type="submit" disabled={loading || success}
            className="w-full bg-primary hover:bg-primary-hover disabled:opacity-60 text-white px-4 py-3 rounded-xl shadow-medium transition-all font-semibold flex items-center justify-center gap-2">
            <span>{loading ? "Joining…" : success ? "Joined!" : "Join Waitlist"}</span>
            {success ? <Check size={20} /> : <ArrowRight size={20} />}
          </button>
        </form>
      </div>
    </div>
  );
}
