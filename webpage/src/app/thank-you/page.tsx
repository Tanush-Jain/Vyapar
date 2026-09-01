import Link from 'next/link';

export default function ThankYouPage() {
  return (
    <div className="flex flex-col items-center justify-center min-h-[60vh] text-center px-4">
      <h1 className="text-4xl font-display font-semibold text-ink mb-4">You're on the list!</h1>
      <p className="text-lg text-text-muted mb-8 max-w-md">
        Thanks for joining the Vyapar waitlist. We'll be in touch as soon as we open up the next batch of invites.
      </p>
      
      <div className="flex flex-col gap-4 w-full max-w-sm">
        <a 
          href="https://twitter.com/intent/tweet?text=I%20just%20joined%20the%20waitlist%20for%20Vyapar%20%E2%80%94%20bounded,%20fail-closed%20AI%20recovery.%20https://vyapar.ai" 
          target="_blank" rel="noreferrer"
          className="bg-surface hover:bg-bg border border-border text-ink px-6 py-3 rounded-sm shadow-low transition-colors font-medium text-center"
        >
          Share on X / Twitter
        </a>
        <Link href="/demo" className="text-primary hover:underline font-medium text-center py-2">
          Play with the Gate Engine Demo again
        </Link>
      </div>
    </div>
  );
}
