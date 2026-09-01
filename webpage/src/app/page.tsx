import Link from 'next/link';

export default function Home() {
  return (
    <div className="flex flex-col items-center justify-center min-h-[80vh] text-center px-4 py-20 relative overflow-hidden">
      {/* Hero background orbs */}
      <div className="absolute inset-0 pointer-events-none -z-10">
        <div className="absolute top-1/4 left-1/4 w-72 h-72 bg-primary/15 rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-accent/10 rounded-full blur-3xl" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[400px] bg-primary/5 rounded-full blur-3xl" />
      </div>

      <div className="inline-flex items-center gap-2 px-4 py-1.5 glass rounded-full text-sm font-medium text-ink mb-10 animate-float-in">
        <span className="w-2 h-2 rounded-full bg-accent animate-pulse"></span>
        Razorpay AI Buildathon 2026
      </div>

      <h1 className="text-5xl md:text-7xl font-display font-bold tracking-tight text-ink mb-6 leading-[1.1]">
        Gated AI<br />
        <span className="text-primary">Revenue Recovery.</span>
      </h1>
      <p className="text-lg md:text-xl text-text-muted max-w-2xl mb-12">
        An autonomous B2B receivables recovery agent that must survive its own adversarial red-team engine before any financial action is executed.
      </p>

      <div className="flex flex-col sm:flex-row gap-4 mb-20">
        <Link href="/demo" className="bg-primary hover:bg-primary-hover text-white px-8 py-3.5 rounded-full shadow-high hover:shadow-high transition-all font-semibold glow-pulse">
          Try Live Demo
        </Link>
        <Link href="/product" className="glass hover:shadow-medium text-ink px-8 py-3.5 rounded-full transition-all font-semibold">
          How it Works
        </Link>
      </div>

      {/* Stats glass strip */}
      <div className="glass rounded-2xl px-8 py-6 grid grid-cols-3 gap-8 max-w-2xl w-full text-center">
        <div>
          <div className="text-3xl font-display font-bold text-ink">14/14</div>
          <div className="text-xs text-text-muted mt-1">Tests passing</div>
        </div>
        <div className="border-x border-border">
          <div className="text-3xl font-display font-bold text-primary">3</div>
          <div className="text-xs text-text-muted mt-1">Defense layers</div>
        </div>
        <div>
          <div className="text-3xl font-display font-bold text-allow">0</div>
          <div className="text-xs text-text-muted mt-1">Unauthorized executions</div>
        </div>
      </div>
    </div>
  );
}
