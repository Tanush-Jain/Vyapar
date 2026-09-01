import Link from 'next/link';

export default function NotFound() {
  return (
    <div className="flex flex-col items-center justify-center min-h-[60vh] text-center px-4">
      <h1 className="text-9xl font-display font-bold text-primary opacity-20 mb-4">404</h1>
      <h2 className="text-3xl font-semibold text-ink mb-4">Gate Closed.</h2>
      <p className="text-text-muted mb-8 max-w-md">
        The page you are looking for has been blocked by our internal router, or it never existed in the first place.
      </p>
      <div className="flex gap-4">
        <Link href="/" className="bg-surface border border-border hover:bg-bg text-ink px-6 py-2 rounded-sm shadow-low transition-colors">
          Back to Home
        </Link>
        <Link href="/waitlist" className="bg-primary hover:bg-primary-hover text-surface-raised px-6 py-2 rounded-sm shadow-medium transition-colors">
          Join Waitlist
        </Link>
      </div>
    </div>
  );
}
