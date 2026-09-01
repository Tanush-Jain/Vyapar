import Link from 'next/link';

export default function AboutPage() {
  return (
    <div className="max-w-4xl mx-auto px-4 py-16">
      <nav className="text-sm text-text-muted mb-8" aria-label="Breadcrumb">
        <ol className="flex space-x-2">
          <li><Link href="/" className="hover:text-primary">Home</Link></li>
          <li>/</li>
          <li className="text-ink" aria-current="page">About</li>
        </ol>
      </nav>

      {/* Relative container so the orb sits behind the heading */}
      <div className="relative mb-12">
        <div className="absolute -top-8 -left-8 w-64 h-64 bg-primary/8 rounded-full blur-3xl pointer-events-none -z-10" />
        <h1 className="text-4xl font-display font-bold text-ink mb-4">About Vyapar</h1>
        <p className="text-xl text-text-muted">Built for the Razorpay AI Buildathon 2026.</p>
      </div>

      <div className="space-y-8 text-text-muted">
        <div className="glass rounded-2xl p-8">
          <h2 className="text-2xl font-semibold text-ink mb-4">The Mission</h2>
          <p className="mb-4">Financial recovery agents promise to automate collections and settlements, but merchants are terrified of handing over the keys. If an AI hallucinates a 90% discount, the merchant loses money.</p>
          <p>Our mission is to prove that by decoupling the <strong className="text-ink">generation</strong> of actions from the <strong className="text-ink">adversarial validation</strong> of actions, we can achieve true, bounded autonomy.</p>
        </div>

        <div className="glass rounded-2xl p-8">
          <h2 className="text-2xl font-semibold text-ink mb-6">The Builder</h2>
          <div className="flex flex-col sm:flex-row gap-8 items-start">
            <div className="w-24 h-24 rounded-2xl bg-gradient-to-br from-primary to-ink flex-shrink-0 flex items-center justify-center text-white text-3xl font-display font-bold shadow-medium">
              T
            </div>
            <div>
              <h3 className="text-xl font-semibold text-ink mb-1">Tanush Jain</h3>
              <p className="text-sm text-primary font-semibold mb-4">Founder & Developer</p>
              <p>An Elite Fintech & AI Systems Hacker focused on deterministic, fail-closed financial state engines. Vyapar is the culmination of research into adversarial red-teaming applied directly to production transaction flows.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
