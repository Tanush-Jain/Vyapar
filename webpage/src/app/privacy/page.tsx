export default function PrivacyPage() {
  return (
    <div className="max-w-3xl mx-auto px-4 py-16 prose prose-blue text-text-muted">
      <h1 className="text-3xl font-display font-semibold text-ink mb-8">Privacy Policy</h1>
      <p>Last updated: September 1, 2026</p>
      
      <h2 className="text-xl font-semibold text-ink mt-8 mb-4">1. Information We Collect</h2>
      <p>We collect email addresses via our waitlist and contact forms. We also use privacy-respecting analytics (if you consent to cookies) to understand site usage.</p>
      
      <h2 className="text-xl font-semibold text-ink mt-8 mb-4">2. How We Use Your Information</h2>
      <p>Your email is used strictly to notify you about Vyapar updates or to respond to your direct inquiries. We do not sell your data.</p>
      
      <h2 className="text-xl font-semibold text-ink mt-8 mb-4">3. Data Security</h2>
      <p>All form submissions are secured via Row-Level Security (RLS) on our database, ensuring public endpoints are insert-only and data cannot be read by unauthorized parties.</p>
    </div>
  );
}
