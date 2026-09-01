import Link from 'next/link';
import { ArrowRight, CheckCircle2, ShieldCheck, Database, GitMerge } from "lucide-react";

export default function ProductPage() {
  const stages = [
    { num: 1, title: "Diagnosis Agent (LangGraph)", desc: "Analyzes overdue invoice history and proposes a structured JSON action.", icon: <Database className="text-primary w-6 h-6" /> },
    { num: 2, title: "Kelan Gate Engine", desc: "Adversarially red-teams the proposed action against strict merchant policy bounds. Verdict: [ALLOW | BLOCK | ESCALATE]. Fails CLOSED on any error.", icon: <ShieldCheck className="text-primary w-6 h-6" /> },
    { num: 3, title: "Executor (If ALLOW)", desc: "Calls Razorpay APIs idempotently, sends the discounted link, and updates invoice state.", icon: <CheckCircle2 className="text-allow w-6 h-6" /> },
    { num: 4, title: "Dead Letter Queue (If BLOCK/ESCALATE)", desc: "Action is aborted immediately, logged, and escalated to human review.", icon: <GitMerge className="text-escalate w-6 h-6" /> },
    { num: 5, title: "Immutable Audit Log", desc: "Records the full trace: Input → Diagnosis → Gate Verdict → DB Result. Powers the Failure Museum.", icon: <Database className="text-ink-soft w-6 h-6" /> }
  ];

  return (
    <div className="max-w-5xl mx-auto px-4 py-16">
      <nav className="text-sm text-text-muted mb-8" aria-label="Breadcrumb">
        <ol className="flex space-x-2">
          <li><Link href="/" className="hover:text-primary">Home</Link></li>
          <li>/</li>
          <li className="text-ink" aria-current="page">Product</li>
        </ol>
      </nav>

      <div className="text-center mb-16 relative">
        <div className="absolute inset-0 -z-10 pointer-events-none">
          <div className="absolute top-0 left-1/2 -translate-x-1/2 w-96 h-48 bg-primary/10 rounded-full blur-3xl" />
        </div>
        <h1 className="text-4xl md:text-5xl font-display font-bold text-ink mb-4">How Vyapar Works</h1>
        <p className="text-lg text-text-muted max-w-2xl mx-auto">
          A deterministic, 5-stage pipeline designed to ensure no autonomous action executes without strict adversarial gating.
        </p>
      </div>

      <div className="relative max-w-3xl mx-auto">
        {/* Connecting line */}
        <div className="absolute left-10 top-12 bottom-12 w-0.5 bg-gradient-to-b from-primary/30 via-border to-transparent hidden md:block" />

        <div className="space-y-5 relative">
          {stages.map((stage) => (
            <div key={stage.num} className="glass rounded-2xl p-6 flex items-start gap-6 relative z-10 hover:shadow-high transition-all duration-200">
              <div className="hidden md:flex flex-shrink-0 w-16 h-16 glass rounded-2xl items-center justify-center">
                {stage.icon}
              </div>
              <div>
                <h3 className="text-xl font-semibold text-ink mb-2">
                  <span className="md:hidden text-primary mr-2">{stage.num}.</span>
                  {stage.title}
                </h3>
                <p className="text-text-muted">{stage.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="mt-16 text-center">
        <Link href="/waitlist" className="inline-flex items-center gap-2 bg-primary hover:bg-primary-hover text-white px-8 py-3.5 rounded-full shadow-medium font-semibold transition-all glow-pulse">
          Join the Waitlist <ArrowRight className="w-4 h-4" />
        </Link>
      </div>
    </div>
  );
}
