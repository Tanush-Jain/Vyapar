"use client"
import Link from 'next/link';
import { useState, useEffect, useCallback } from 'react';
import { ShieldCheck, ShieldAlert, ShieldX, RefreshCw } from 'lucide-react';

type AuditRow = {
  id: number;
  invoice_id: string;
  proposed_action_type: string;
  proposed_action_payload: string;
  verdict: string;
  reason: string;
  policy_rule_triggered: string | null;
  full_request: string;
  full_response: string;
  timestamp: number;
};

const verdictIcon = { ALLOW: ShieldCheck, BLOCK: ShieldX, ESCALATE: ShieldAlert };
const verdictBorder = { ALLOW: "border-allow", BLOCK: "border-block", ESCALATE: "border-escalate" };
const verdictText = { ALLOW: "text-allow", BLOCK: "text-block", ESCALATE: "text-escalate" };
const verdictBg = { ALLOW: "bg-allow/10", BLOCK: "bg-block/10", ESCALATE: "bg-escalate/10" };

export default function FailureMuseum() {
  const [ledger, setLedger] = useState<AuditRow[]>([]);
  const [selected, setSelected] = useState<AuditRow | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastFetch, setLastFetch] = useState<Date | null>(null);

  const fetchAuditLog = useCallback(async () => {
    try {
      const res = await fetch("http://localhost:8000/api/v1/dashboard/audit-log");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data: AuditRow[] = await res.json();
      setLedger(data);
      setLastFetch(new Date());
      setError("");
      if (data.length > 0) setSelected(prev => prev ?? data[0]);
    } catch (err: any) {
      setError(`Cannot reach backend: ${err.message}`);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAuditLog();
    const interval = setInterval(fetchAuditLog, 10_000);
    return () => clearInterval(interval);
  }, [fetchAuditLog]);

  const formatTs = (ts: number) => new Date(ts * 1000).toLocaleTimeString();

  const prettyJson = (str: string) => {
    try { return JSON.stringify(JSON.parse(str), null, 2); }
    catch { return str; }
  };

  return (
    <div className="flex h-[calc(100vh-4rem)] bg-dark-bg text-dark-text overflow-hidden">
      {/* LEFT — Ledger */}
      <div className="w-80 shrink-0 border-r border-dark-surface flex flex-col">
        <div className="px-4 py-3 border-b border-dark-surface flex justify-between items-center">
          <h2 className="font-semibold text-white text-sm">Audit Ledger</h2>
          <div className="flex items-center gap-2">
            {lastFetch && <span className="text-xs text-gray-500">{formatTs(lastFetch.getTime() / 1000)}</span>}
            <button onClick={fetchAuditLog} className="p-1 text-gray-500 hover:text-white transition-colors">
              <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
            </button>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-3 space-y-2">
          {error && (
            <div className="text-block text-xs p-3 bg-block/10 rounded-lg border border-block/20">{error}</div>
          )}
          {!error && ledger.length === 0 && !loading && (
            <div className="text-gray-500 text-xs p-4 text-center">
              No entries yet. Fire a payload on the <Link href="/demo" className="text-primary hover:underline">Demo page</Link>.
            </div>
          )}
          {ledger.map(row => {
            const v = row.verdict as keyof typeof verdictBorder;
            const Icon = verdictIcon[v] ?? ShieldCheck;
            const isSelected = selected?.id === row.id;
            return (
              <button key={row.id} onClick={() => setSelected(row)}
                className={`w-full text-left bg-dark-surface rounded-xl p-3 border-l-4 transition-all ${verdictBorder[v] ?? "border-gray-700"} ${isSelected ? "ring-1 ring-white/20" : "opacity-70 hover:opacity-100"}`}>
                <div className="flex justify-between items-start mb-1.5">
                  <span className="font-mono text-xs font-semibold text-white truncate">{row.invoice_id}</span>
                  <span className="text-[10px] text-gray-500 shrink-0 ml-2">{formatTs(row.timestamp)}</span>
                </div>
                <div className={`text-[10px] font-bold px-2 py-0.5 rounded-sm inline-flex items-center gap-1 ${verdictText[v] ?? "text-gray-400"} ${verdictBg[v] ?? ""}`}>
                  <Icon size={10} />
                  {row.verdict}{row.policy_rule_triggered ? `: ${row.policy_rule_triggered}` : ""}
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* RIGHT — Timeline */}
      <div className="flex-1 flex flex-col overflow-hidden">
        <div className="px-6 py-3 border-b border-dark-surface shrink-0">
          <h2 className="font-semibold text-white text-sm">Explainability Timeline</h2>
        </div>

        {!selected ? (
          <div className="flex-1 flex items-center justify-center text-gray-500 text-sm">Select an entry.</div>
        ) : (
          <div className="flex-1 overflow-y-auto p-8 space-y-8 max-w-3xl">
            <div className="relative pl-8 border-l-2 border-white/10">
              <div className="absolute w-3.5 h-3.5 bg-primary rounded-full -left-[7px] top-1" />
              <p className="text-xs text-gray-500 mb-1">Node 1 — Diagnosis Agent Output</p>
              <p className="text-white">Action: <span className="font-mono text-primary">{selected.proposed_action_type}</span></p>
              <pre className="mt-2 text-xs font-mono text-gray-400 bg-white/5 rounded-lg p-3 overflow-x-auto">{prettyJson(selected.proposed_action_payload)}</pre>
            </div>

            <div className="relative pl-8 border-l-2 border-white/10">
              <div className="absolute w-3.5 h-3.5 bg-gray-600 rounded-full -left-[7px] top-1" />
              <p className="text-xs text-gray-500 mb-2">Node 2 — Full Evaluated Request</p>
              <pre className="text-xs font-mono text-gray-300 bg-[#07162B] rounded-xl p-4 overflow-x-auto border border-white/5">{prettyJson(selected.full_request)}</pre>
            </div>

            <div className="relative pl-8 border-l-2 border-white/10">
              <div className="absolute w-3.5 h-3.5 bg-gray-600 rounded-full -left-[7px] top-4" />
              {(() => {
                const v = selected.verdict as keyof typeof verdictIcon;
                const Icon = verdictIcon[v] ?? ShieldCheck;
                return (
                  <div className="bg-dark-surface border border-white/10 rounded-xl p-4 flex items-center gap-4">
                    <Icon size={32} className={verdictText[v] ?? "text-gray-400"} />
                    <div>
                      <p className="font-semibold text-white">Kelan Engine verdict</p>
                      <p className="text-xs text-gray-500">Immutably recorded in audit log</p>
                    </div>
                  </div>
                );
              })()}
            </div>

            <div className="relative pl-8">
              <div className="absolute w-3.5 h-3.5 bg-gray-600 rounded-full -left-[7px] top-1" />
              <p className="text-xs text-gray-500 mb-2">Node 4 — Gate Verdict Response</p>
              <pre className="text-xs font-mono text-gray-300 bg-[#07162B] rounded-xl p-4 overflow-x-auto border border-white/5">{prettyJson(selected.full_response)}</pre>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
