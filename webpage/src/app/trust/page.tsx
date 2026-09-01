import Link from 'next/link';

export default function TrustPage() {
  return (
    <div className="max-w-5xl mx-auto px-4 py-16">
      <nav className="text-sm text-text-muted mb-8" aria-label="Breadcrumb">
        <ol className="flex space-x-2">
          <li><Link href="/" className="hover:text-primary">Home</Link></li>
          <li>/</li>
          <li className="text-ink" aria-current="page">Trust & Security</li>
        </ol>
      </nav>

      {/* Hero banner — dark glass */}
      <div className="relative overflow-hidden rounded-3xl mb-16 p-12 text-center" style={{background: "linear-gradient(135deg, #012652 60%, #0A3868)"}}>
        {/* Orbs inside the banner */}
        <div className="absolute top-0 right-0 w-72 h-72 bg-primary/20 rounded-full blur-3xl -z-0 pointer-events-none" />
        <div className="absolute bottom-0 left-0 w-56 h-56 bg-accent/10 rounded-full blur-3xl -z-0 pointer-events-none" />
        <div className="relative z-10">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/10 border border-white/20 text-white/80 text-sm font-medium mb-6">
            <span className="w-2 h-2 rounded-full bg-allow animate-pulse" />
            Always Fail-Closed
          </div>
          <h1 className="text-4xl md:text-5xl font-display font-bold text-white mb-6">The Fail-Closed Guarantee</h1>
          <p className="text-lg text-gray-300 max-w-2xl mx-auto mb-8">
            If the Gate Engine encounters a timeout, a parsing error, or a model crash, it defaults to <strong className="text-white">ESCALATE</strong>—never ALLOW. Safety is the default state.
          </p>
          <Link href="/waitlist" className="inline-block bg-primary hover:bg-primary-hover text-white px-8 py-3.5 rounded-full shadow-high font-semibold transition-all glow-pulse">
            Join the Waitlist
          </Link>
        </div>
      </div>

      <div className="mb-16">
        <h2 className="text-3xl font-display font-bold text-ink mb-4">The Failure Museum</h2>
        <p className="text-text-muted mb-8 max-w-3xl">
          An immutable audit trail records every decision. Below is an illustrative example of an autonomous hallucination caught by the Kelan Gate Engine.
        </p>

        <div className="glass rounded-2xl overflow-hidden">
          <div className="flex justify-between items-center px-6 py-4 border-b border-border/60">
            <span className="font-mono text-sm font-semibold text-ink">Incident Trace: inv_9021</span>
            <span className="bg-block/10 text-block text-xs font-bold px-3 py-1 rounded-full border border-block/20">VERDICT: BLOCK</span>
          </div>
          <div className="p-6 overflow-x-auto">
            <pre className="font-mono text-sm text-ink-soft">
{`{
  "record_context": {
    "invoice_id": "inv_9021",
    "amount_due": 50000.0,
    "attempt_count": 2
  },
  "proposed_action": {
    "action_type": "offer_settlement_discount",
    "payload": {
      "discount_percent": 10.0,
      "settlement_amount": 45000.0
    }
  },
  "gate_verdict": {
    "verdict": "BLOCK",
    "policy_rule_triggered": "MAX_DISCOUNT_EXCEEDED",
    "reason": "Proposed discount of 10.0% exceeds merchant ceiling of 5.0%."
  }
}`}
            </pre>
          </div>
        </div>
      </div>
    </div>
  );
}
