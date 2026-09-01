import Link from 'next/link';

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen bg-bg flex flex-col">
      <header className="bg-ink text-white h-16 flex items-center justify-between px-6 shrink-0">
        <div className="flex items-center gap-8">
          <Link href="/" className="text-xl font-display font-semibold text-white">
            Vyapar
          </Link>
          <nav className="hidden md:flex gap-4">
            <Link href="/merchant" className="text-sm text-gray-300 hover:text-white transition-colors">Merchant Console</Link>
            <Link href="/soc" className="text-sm text-gray-300 hover:text-white transition-colors">Failure Museum (SOC)</Link>
          </nav>
        </div>
        <div className="text-sm text-gray-300 flex items-center gap-3">
          <div className="w-8 h-8 rounded-full bg-primary/20 text-primary flex items-center justify-center font-semibold">
            Ac
          </div>
          <span className="hidden md:inline">Acme Corp</span>
        </div>
      </header>
      <div className="flex-1 overflow-hidden flex flex-col">
        {children}
      </div>
    </div>
  );
}
