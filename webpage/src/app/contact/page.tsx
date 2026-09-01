"use client"
import { useState } from 'react';
import { Send, Check } from 'lucide-react';
import { supabase } from '@/lib/supabase';

export default function ContactPage() {
  const [formData, setFormData] = useState({ name: "", email: "", message: "" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const { error: dbError } = await supabase.from('contact_submissions').insert([formData]);
      if (dbError) throw dbError;
      setSuccess(true);
      setFormData({ name: "", email: "", message: "" });
      setTimeout(() => setSuccess(false), 3000);
    } catch (err: any) {
      setError(err.message || "Failed to send message.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto px-4 py-16 relative">
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-96 h-48 bg-primary/10 rounded-full blur-3xl pointer-events-none -z-10" />
      <h1 className="text-4xl font-display font-bold text-ink mb-2">Contact Us</h1>
      <p className="text-text-muted mb-10">Have a specific compliance requirement? Let's chat.</p>
      <form onSubmit={handleSubmit} className="glass rounded-3xl p-8 shadow-high space-y-6">
        <div>
          <label htmlFor="name" className="block text-sm font-semibold text-ink-soft mb-1.5">Name</label>
          <input id="name" required value={formData.name} onChange={e => setFormData({...formData, name: e.target.value})}
            className="w-full bg-white/70 border border-white/80 backdrop-blur-sm rounded-xl px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-primary/40" />
        </div>
        <div>
          <label htmlFor="email" className="block text-sm font-semibold text-ink-soft mb-1.5">Email</label>
          <input type="email" id="email" required value={formData.email} onChange={e => setFormData({...formData, email: e.target.value})}
            className="w-full bg-white/70 border border-white/80 backdrop-blur-sm rounded-xl px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-primary/40" />
        </div>
        <div>
          <label htmlFor="message" className="block text-sm font-semibold text-ink-soft mb-1.5">Message</label>
          <textarea id="message" required rows={4} value={formData.message} onChange={e => setFormData({...formData, message: e.target.value})}
            className="w-full bg-white/70 border border-white/80 backdrop-blur-sm rounded-xl px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-primary/40 resize-none" />
        </div>
        {error && <p className="text-block text-sm">{error}</p>}
        {success && <p className="text-allow text-sm font-medium">Message sent!</p>}
        <button type="submit" disabled={loading}
          className="bg-primary hover:bg-primary-hover text-white px-6 py-2.5 rounded-full shadow-medium transition-all font-semibold flex items-center gap-2 disabled:opacity-60">
          <span>{loading ? "Sending…" : "Send Message"}</span>
          {success ? <Check size={18} /> : <Send size={18} />}
        </button>
      </form>
      <div className="mt-8 text-center text-sm text-text-muted">
        Prefer direct email? <a href="mailto:hello@vyapar.ai" className="text-primary hover:underline">hello@vyapar.ai</a>
      </div>
    </div>
  );
}
