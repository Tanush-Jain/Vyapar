"use client"
import Link from 'next/link';
import { useState, useEffect } from 'react';
import { Menu, X } from 'lucide-react';

const NAV_LINKS = [
  { href: "/product", label: "Product" },
  { href: "/trust",   label: "Trust & Security" },
  { href: "/demo",    label: "Demo" },
  { href: "/faq",     label: "FAQ" },
];

export function Navbar() {
  const [open, setOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 12);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <>
      <div className="fixed top-4 inset-x-0 z-50 flex justify-center pointer-events-none">
        <nav
          className={`pointer-events-auto glass-nav rounded-full px-4 py-2 flex items-center gap-3 transition-all duration-300 ${scrolled ? "shadow-high scale-[0.98]" : ""}`}
          style={{ width: "min(780px, 94vw)" }}
          aria-label="Main navigation"
        >
          <Link href="/" className="mr-2 text-lg font-display font-bold text-ink shrink-0 tracking-tight hover:text-primary transition-colors">
            Vyapar
          </Link>

          <div className="hidden md:flex items-center gap-1 flex-1 justify-center">
            {NAV_LINKS.map(({ href, label }) => (
              <Link key={href} href={href}
                className="text-sm font-medium text-ink-soft hover:text-primary hover:bg-primary/5 px-3 py-1.5 rounded-full transition-all duration-150">
                {label}
              </Link>
            ))}
          </div>

          <Link href="/waitlist"
            className="hidden md:inline-flex shrink-0 items-center gap-1.5 bg-primary hover:bg-primary-hover text-white text-sm font-semibold px-4 py-1.5 rounded-full shadow-medium hover:shadow-high transition-all duration-200">
            Join Waitlist
          </Link>

          <button onClick={() => setOpen(!open)} aria-expanded={open} aria-label="Toggle mobile menu"
            className="md:hidden ml-auto p-2 text-ink-soft hover:text-primary rounded-full hover:bg-primary/5 transition-colors">
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </nav>
      </div>

      {open && (
        <div className="fixed top-20 inset-x-4 z-40 glass rounded-2xl p-4 shadow-high animate-float-in md:hidden" style={{ maxWidth: "420px", margin: "0 auto" }}>
          <div className="flex flex-col gap-1">
            {NAV_LINKS.map(({ href, label }) => (
              <Link key={href} href={href} onClick={() => setOpen(false)}
                className="text-sm font-medium text-ink-soft hover:text-primary hover:bg-primary/5 px-4 py-3 rounded-xl transition-all">
                {label}
              </Link>
            ))}
            <div className="mt-2 pt-3 border-t border-border">
              <Link href="/waitlist" onClick={() => setOpen(false)}
                className="block w-full text-center bg-primary hover:bg-primary-hover text-white text-sm font-semibold px-4 py-2.5 rounded-full transition-all shadow-medium">
                Join Waitlist
              </Link>
            </div>
          </div>
        </div>
      )}

      <div className="h-20" aria-hidden="true" />
    </>
  );
}
