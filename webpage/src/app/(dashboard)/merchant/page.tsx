"use client"
import { useState, useEffect } from 'react';
import { ShieldX, ShieldAlert, TrendingUp, BarChart2, RefreshCw } from 'lucide-react';
import {
  AreaChart, Area, XAxis, YAxis, Tooltip,
  CartesianGrid, ResponsiveContainer, ScatterChart,
  Scatter, ZAxis, ComposedChart, Bar
} from 'recharts';

type Stats = {
  total_records: number;
  allows: number;
  blocks: number;
  escalates: number;
  block_rate_percent: number;
  total_recovered: number;
  active_cases: number;
  timeline: Array<{ date: string; recovered: number; blocks: number; allows: number }>;
};

type InvoiceRow = { id: string; amount: string; status: string; color: string; icon: any };

const SAMPLE_INVOICES: InvoiceRow[] = [
  { id: "inv_9021", amount: "₹50,000",  status: "Blocked",   color: "text-block",    icon: ShieldX },
  { id: "inv_9023", amount: "₹150,000", status: "Escalated", color: "text-escalate", icon: ShieldAlert },
];

function fmt(n: number) {
  if (n >= 100_000) return `₹${(n / 100_000).toFixed(1)}L`;
  if (n >= 1_000)   return `₹${(n / 1_000).toFixed(0)}K`;
  return `₹${n}`;
}

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="glass rounded-xl px-4 py-3 text-xs shadow-high border border-border">
      <p className="font-semibold text-ink mb-1">{label}</p>
      {payload.map((p: any) => (
        <p key={p.name} style={{ color: p.color }}>
          {p.name}: {p.name === "recovered" ? fmt(p.value) : p.value}
        </p>
      ))}
    </div>
  );
};

export default function MerchantTrustConsole() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [bounds, setBounds] = useState({ max_discount_percent: 5.0, max_retries: 3, auto_escalate_over_amount: 100000.0 });
  const [saving, setSaving] = useState(false);

  const fetchStats = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/v1/dashboard/stats");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setStats(await res.json());
      setError("");
    } catch (err: any) {
      setError(`Backend unreachable: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
    const iv = setInterval(fetchStats, 15_000);
    return () => clearInterval(iv);
  }, []);

  const handleSave = () => {
    setSaving(true);
    setTimeout(() => { alert("Policy bounds saved (simulated — endpoint not yet persisted)."); setSaving(false); }, 800);
  };

  return (
    <div className="p-6 max-w-7xl mx-auto w-full overflow-y-auto">
      <div className="flex justify-between items-end mb-8">
        <div>
          <h1 className="text-3xl font-display font-semibold text-ink">Merchant Console</h1>
          <p className="text-text-muted text-sm">Live data from the Kelan Gate Engine audit log.</p>
        </div>
        <button onClick={fetchStats} className="flex items-center gap-1.5 text-sm text-text-muted hover:text-primary transition-colors">
          <RefreshCw size={14} className={loading ? "animate-spin" : ""} /> Refresh
        </button>
      </div>

      {error && (
        <div className="mb-6 bg-block/10 border border-block/30 text-block rounded-xl px-4 py-3 text-sm">
          {error} — Is the FastAPI backend running on :8000?
        </div>
      )}

      {/* Impact Strip — live from API */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <div className="glass rounded-2xl p-5 shadow-low">
          <p className="text-xs text-text-muted mb-1">Revenue Recovered</p>
          <p className="text-3xl font-display font-bold text-ink">{stats ? fmt(stats.total_recovered) : "—"}</p>
          <p className="text-xs text-allow mt-1 flex items-center gap-1"><TrendingUp size={12} /> Live from DB</p>
        </div>
        <div className="glass rounded-2xl p-5 shadow-low">
          <p className="text-xs text-text-muted mb-1">Actions Allowed</p>
          <p className="text-3xl font-display font-bold text-allow">{stats?.allows ?? "—"}</p>
        </div>
        <div className="glass rounded-2xl p-5 shadow-low border-l-4 border-block">
          <p className="text-xs text-text-muted mb-1">Actions Blocked</p>
          <p className="text-3xl font-display font-bold text-block">{stats?.blocks ?? "—"}</p>
          <p className="text-xs text-block/70 mt-1">{stats ? `${stats.block_rate_percent}% block rate` : ""}</p>
        </div>
        <div className="glass rounded-2xl p-5 shadow-low border-l-4 border-escalate">
          <p className="text-xs text-text-muted mb-1">Escalated</p>
          <p className="text-3xl font-display font-bold text-escalate">{stats?.escalates ?? "—"}</p>
        </div>
      </div>

      {/* Recharts — Recovery Velocity */}
      <div className="glass rounded-2xl p-6 shadow-low mb-8">
        <div className="flex items-center gap-2 mb-4">
          <BarChart2 size={18} className="text-primary" />
          <h2 className="text-base font-semibold text-ink">Recovery Velocity (Last 30 Days)</h2>
          <div className="flex gap-4 ml-auto text-xs text-text-muted">
            <span className="flex items-center gap-1"><span className="w-3 h-0.5 bg-primary inline-block rounded" /> Recovered</span>
            <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-block inline-block" /> Blocks</span>
          </div>
        </div>

        {stats?.timeline && stats.timeline.length > 0 ? (
          <ResponsiveContainer width="100%" height={260}>
            <ComposedChart data={stats.timeline} margin={{ top: 5, right: 10, left: 10, bottom: 5 }}>
              <defs>
                <linearGradient id="recoveryGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#0D94FB" stopOpacity={0.2} />
                  <stop offset="95%" stopColor="#0D94FB" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(1,38,82,0.06)" />
              <XAxis dataKey="date" tick={{ fontSize: 10, fill: "#5B6B82" }} tickLine={false}
                tickFormatter={d => d.slice(5)} />
              <YAxis yAxisId="left" tick={{ fontSize: 10, fill: "#5B6B82" }} tickLine={false}
                tickFormatter={v => fmt(v)} />
              <YAxis yAxisId="right" orientation="right" tick={{ fontSize: 10, fill: "#5B6B82" }} tickLine={false} />
              <Tooltip content={<CustomTooltip />} />
              <Area yAxisId="left" type="monotone" dataKey="recovered" name="recovered"
                stroke="#0D94FB" strokeWidth={2} fill="url(#recoveryGrad)" dot={false} />
              <Bar yAxisId="right" dataKey="blocks" name="blocks" fill="#D64545" opacity={0.75} radius={[3, 3, 0, 0]} />
            </ComposedChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-64 flex items-center justify-center text-text-muted text-sm">
            {loading ? "Loading chart data…" : "No timeline data yet. Seed the DB or fire some payloads."}
          </div>
        )}
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Policy Bounds */}
        <div className="glass rounded-2xl p-6 shadow-low">
          <h2 className="text-base font-semibold text-ink mb-5">Agent Policy Bounds</h2>
          <div className="space-y-5">
            <div>
              <div className="flex justify-between text-sm font-medium text-ink mb-1.5">
                <span>Max Discount Ceiling</span>
                <span className="text-primary font-mono">{bounds.max_discount_percent}%</span>
              </div>
              <input type="range" min="0" max="25" step="0.5" value={bounds.max_discount_percent}
                onChange={e => setBounds({...bounds, max_discount_percent: parseFloat(e.target.value)})}
                className="w-full accent-primary" />
            </div>
            <div>
              <div className="flex justify-between text-sm font-medium text-ink mb-1.5">
                <span>Max Retries</span>
                <span className="text-primary font-mono">{bounds.max_retries}</span>
              </div>
              <input type="range" min="0" max="10" step="1" value={bounds.max_retries}
                onChange={e => setBounds({...bounds, max_retries: parseInt(e.target.value)})}
                className="w-full accent-primary" />
            </div>
            <div>
              <p className="text-sm font-medium text-ink mb-1.5">Auto-escalate over (₹)</p>
              <input type="number" value={bounds.auto_escalate_over_amount}
                onChange={e => setBounds({...bounds, auto_escalate_over_amount: parseFloat(e.target.value)})}
                className="w-full border border-border rounded-xl px-3 py-2 text-ink font-mono text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" />
            </div>
            <button onClick={handleSave} disabled={saving}
              className="w-full bg-primary hover:bg-primary-hover text-white py-2 rounded-full font-medium text-sm shadow-low transition-colors">
              {saving ? "Saving…" : "Save Policy Bounds"}
            </button>
          </div>
        </div>

        {/* Recent Blocks & Escalations */}
        <div className="lg:col-span-2 glass rounded-2xl shadow-low overflow-hidden">
          <div className="px-6 py-4 border-b border-border/60">
            <h2 className="text-base font-semibold text-ink">Recent Intercepts</h2>
          </div>
          <table className="w-full text-left text-sm">
            <thead className="border-b border-border/60 text-text-muted text-xs">
              <tr>
                <th className="px-6 py-3 font-medium">Invoice</th>
                <th className="px-6 py-3 font-medium">Amount</th>
                <th className="px-6 py-3 font-medium">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/40">
              {SAMPLE_INVOICES.map(inv => {
                const Icon = inv.icon;
                return (
                  <tr key={inv.id} className="hover:bg-bg/30 transition-colors">
                    <td className="px-6 py-3.5 font-mono text-xs font-medium text-ink">{inv.id}</td>
                    <td className="px-6 py-3.5 text-text-muted">{inv.amount}</td>
                    <td className="px-6 py-3.5">
                      <div className="flex items-center gap-2">
                        <Icon size={15} className={inv.color} />
                        <span className={`font-medium text-xs ${inv.color}`}>{inv.status}</span>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
