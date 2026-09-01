"use client"
import Link from 'next/link';
import { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';

const faqs = [
  { q: "Why not just use a standard LLM agent?", a: "Standard agents hallucinate and make unauthorized financial commitments. Vyapar uses a strict, adversarial Gate Engine to block any action that violates merchant policy or logical boundaries." },
  { q: "What is 'fail-closed' architecture?", a: "If the Gate Engine encounters a timeout, a parsing error, or a model crash, it defaults to blocking the action (ESCALATE) rather than allowing it to proceed. Safety is the default state." },
  { q: "Do I need to change my Razorpay integration?", a: "No. Vyapar hooks into your existing Razorpay dashboard and invoices using standard API keys. It acts as an autonomous operator on top of your existing infrastructure." },
  { q: "How does the Failure Museum work?", a: "Every decision—allowed or blocked—is recorded in an immutable audit log. The Failure Museum lets you replay exact scenarios to see why the Gate Engine blocked an action." },
  { q: "What models power the Gate Engine?", a: "The Gate Engine uses nemotron-mini:latest via Ollama, prompted specifically for adversarial red-teaming and entirely decoupled from the generation agent." }
];

export default function FAQPage() {
  const [openIndex, setOpenIndex] = useState<number | null>(0);

  return (
    <div className="max-w-3xl mx-auto px-4 py-16">
      <nav className="text-sm text-text-muted mb-8" aria-label="Breadcrumb">
        <ol className="flex space-x-2">
          <li><Link href="/" className="hover:text-primary">Home</Link></li>
          <li>/</li>
          <li className="text-ink" aria-current="page">FAQ</li>
        </ol>
      </nav>
      <h1 className="text-4xl font-display font-bold text-ink mb-4">Frequently Asked Questions</h1>
      <p className="text-text-muted mb-12">Everything you need to know about Vyapar and the Gate Engine.</p>
      <div className="space-y-3">
        {faqs.map((faq, idx) => (
          <div key={idx} className={`glass rounded-2xl overflow-hidden transition-all duration-200 ${openIndex === idx ? 'shadow-high' : 'hover:shadow-medium'}`}>
            <button onClick={() => setOpenIndex(openIndex === idx ? null : idx)}
              className="w-full text-left px-6 py-5 flex justify-between items-center"
              aria-expanded={openIndex === idx}>
              <span className="font-semibold text-ink pr-4">{faq.q}</span>
              <span className="text-text-muted flex-shrink-0">
                {openIndex === idx ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
              </span>
            </button>
            {openIndex === idx && (
              <div className="px-6 pb-5 pt-1 text-text-muted border-t border-border/50">{faq.a}</div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
