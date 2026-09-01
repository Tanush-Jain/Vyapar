export default function TermsPage() {
  return (
    <div className="max-w-3xl mx-auto px-4 py-16 prose prose-blue text-text-muted">
      <h1 className="text-3xl font-display font-semibold text-ink mb-8">Terms of Service</h1>
      <p>Last updated: September 1, 2026</p>
      
      <h2 className="text-xl font-semibold text-ink mt-8 mb-4">1. Acceptance of Terms</h2>
      <p>By accessing the Vyapar website and Live Demo, you agree to be bound by these terms.</p>
      
      <h2 className="text-xl font-semibold text-ink mt-8 mb-4">2. Live Demo Usage</h2>
      <p>The Live Demo is provided for illustrative purposes. It runs against a test-mode API and does not execute real financial transactions. Do not attempt to use the demo for real invoicing.</p>
      
      <h2 className="text-xl font-semibold text-ink mt-8 mb-4">3. Disclaimer of Warranties</h2>
      <p>The site is provided "as is". While we guarantee our Gate Engine fails closed, the marketing site itself is provided without warranties of any kind.</p>
    </div>
  );
}
