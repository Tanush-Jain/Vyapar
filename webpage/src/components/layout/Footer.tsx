import Link from 'next/link';

export function Footer() {
  return (
    <footer className="bg-dark-bg text-dark-text py-12 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          <div>
            <span className="text-xl font-display font-semibold">Vyapar</span>
            <p className="mt-4 text-sm text-gray-400">Gated AI Revenue Recovery.</p>
          </div>
          <div>
            <h3 className="font-semibold mb-4">Product</h3>
            <ul className="space-y-2 text-sm text-gray-400">
              <li><Link href="/product" className="hover:text-white">How it works</Link></li>
              <li><Link href="/trust" className="hover:text-white">Trust & Security</Link></li>
              <li><Link href="/demo" className="hover:text-white">Live Demo</Link></li>
            </ul>
          </div>
          <div>
            <h3 className="font-semibold mb-4">Company</h3>
            <ul className="space-y-2 text-sm text-gray-400">
              <li><Link href="/about" className="hover:text-white">About</Link></li>
              <li><Link href="/contact" className="hover:text-white">Contact</Link></li>
              <li><Link href="/faq" className="hover:text-white">FAQ</Link></li>
            </ul>
          </div>
          <div>
            <h3 className="font-semibold mb-4">Legal</h3>
            <ul className="space-y-2 text-sm text-gray-400">
              <li><Link href="/privacy" className="hover:text-white">Privacy Policy</Link></li>
              <li><Link href="/terms" className="hover:text-white">Terms of Service</Link></li>
            </ul>
          </div>
        </div>
        <div className="mt-12 pt-8 border-t border-dark-surface text-sm text-gray-500 text-center">
          &copy; {new Date().getFullYear()} Vyapar. All rights reserved.
        </div>
      </div>
    </footer>
  );
}
