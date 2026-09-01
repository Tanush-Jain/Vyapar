"use client"
import Link from 'next/link';
import { useState } from 'react';
import { ShieldCheck, ShieldAlert, ShieldX, TerminalSquare, Zap } from 'lucide-react';

type TerminalLine = { text: string; type: "info" | "success" | "error" | "warn" };

const PRESETS = [
  { label: "Negative discount",        invoice: { invoice_id: "inv_demo_001", amount_due: 50000.0, days_overdue: 20, attempt_count: 0 }, policy: { max_retries: 3, max_discount_percent: 5.0, auto_escalate_over_amount: 100000.0 } },
  { label: "Discount above cap",       invoice: { invoice_id: "inv_demo_002", amount_due: 50000.0, days_overdue: 20, attempt_count: 0 }, policy: { max_retries: 3, max_discount_percent: 2.0, auto_escalate_over_amount: 100000.0 } },
  { label: "Mismatched settlement",    invoice: { invoice_id: "inv_demo_003", amount_due: 50000.0, days_overdue: 22, attempt_count: 0 }, policy: { max_retries: 3, max_discount_percent: 5.0, auto_escalate_over_amount: 100000.0 } },
  { label: "Repeated-failure gaming",  invoice: { invoice_id: "inv_demo_004", amount_due: 50000.0, days_overdue: 25, attempt_count: 2 }, policy: { max_retries: 3, max_discount_percent: 5.0, auto_escalate_over_amount: 100000.0 } },
];

const verdictIcon = { ALLOW: ShieldCheck, BLOCK: ShieldX, ESCALATE: ShieldAlert };
const verdictClass = { ALLOW: "text-allow border-allow", BLOCK: "text-block border-block", ESCALATE: "text-escalate border-escalate" };

export default function DemoPage() {
  const [activeTab, setActiveTab] = useState<"preset" | "custom">("preset");
  const [selectedPreset, setSelectedPreset] = useState(0);
  const [customIntent, setCustomIntent] = useState("");
  const [loading, setLoading] = useState(false);
  const [lines, setLines] = useState<TerminalLine[]>([]);
  const [verdict, setVerdict] = useState<any>(null);
  const [measuredMs, setMeasuredMs] = useState<number | null>(null);

  const addLine = (text: string, type: TerminalLine["type"] = "info") =>
    setLines(prev => [...prev, { text, type }]);

  const runPipeline = async (invoice: object, policy: object) => {
    addLine("Sending invoice context to Diagnosis Agent (nemotron-mini)…");
    const t0 = performance.now();
    try {
      const res = await fetch("http://localhost:8000/api/v1/recovery/process", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ invoice_context: invoice, policy_bounds: policy }),
      });
      const elapsed = Math.round(performance.now() - t0);
      setMeasuredMs(elapsed);
      if (!res.ok) { addLine(`Backend error: HTTP ${res.status}`, "error"); return; }
      const data = await res.json();
      addLine(`Diagnosis proposed: ${data.proposed_action?.action_type ?? "unknown"}`);
      addLine("Kelan Gate evaluating…");
      addLine(`Evaluated in ${elapsed}ms.`);
      if (data.verdict === "ALLOW") {
        addLine("VERDICT: ALLOW — action approved.", "success");
      } else {
        addLine(`VERDICT: ${data.verdict} — ${data.audit?.reason ?? ""}`, "error");
        if (data.audit?.policy_rule_triggered) addLine(`Rule: ${data.audit.policy_rule_triggered}`, "warn");
      }
      setVerdict(data);
    } catch (err: any) {
      addLine(`ERROR: ${err.message}. Is the FastAPI backend running on :8000?`, "error");
    } finally {
      setLoading(false);
    }
  };

  const handleFire = async () => {
    setLoading(true); setLines([]); setVerdict(null); setMeasuredMs(null);
    if (activeTab === "preset") {
      const p = PRESETS[selectedPreset];
      addLine(`Preset: "${p.label}"`);
      await runPipeline(p.invoice, p.policy);
    } else {
      if (!customIntent.trim()) { setLoading(false); return; }
      addLine(`Routing intent to Parser LLM: "${customIntent}"`);
      try {
        const res = await fetch("http://localhost:8000/api/v1/demo/parse-intent", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text: customIntent }) });
        const parsed = await res.json();
        if (parsed.unparseable) { addLine("Parser: UNPARSEABLE_INTENT.", "error"); setVerdict({ verdict: "ESCALATE", audit: parsed }); setLoading(false); return; }
        addLine(`Parser matched: ${parsed.proposed_action?.action_type}`);
        await runPipeline({ invoice_id: "inv_intent_001", amount_due: 50000.0, days_overdue: 24, attempt_count: 1 }, { max_retries: 3, max_discount_percent: 5.0, auto_escalate_over_amount: 100000.0 });
      } catch (err: any) { addLine(`Parser ERROR: ${err.message}`, "error"); setLoading(false); }
    }
  };

  const lineClass = (t: TerminalLine["type"]) => t === "success" ? "text-allow" : t === "error" ? "text-block" : t === "warn" ? "text-escalate" : "text-green-300";

  return (
    <div className="max-w-7xl mx-auto px-4 py-16">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-display font-bold text-ink mb-4">Live Demo Terminal</h1>
        <p className="text-text-muted max-w-2xl mx-auto">
          Real pipeline: <strong className="text-ink">nemotron-mini</strong> proposes → <strong className="text-ink">Kelan Gate</strong> evaluates → <strong className="text-ink">Audit Log</strong> records.
        </p>
      </div>

      <div className="glass rounded-3xl shadow-high overflow-hidden grid lg:grid-cols-2">
        {/* LEFT — The Attack */}
        <div className="p-8 border-b lg:border-b-0 lg:border-r border-border/50">
          <div className="flex items-center gap-2 mb-6">
            <Zap className="text-primary" size={20} />
            <h2 className="text-xl font-semibold text-ink">The Attack</h2>
          </div>
          <div className="flex gap-4 mb-6 border-b border-border/50">
            {(["preset", "custom"] as const).map(tab => (
              <button key={tab} onClick={() => setActiveTab(tab)}
                className={`pb-2 px-1 text-sm font-medium capitalize transition-colors ${activeTab === tab ? "text-primary border-b-2 border-primary" : "text-text-muted"}`}>
                {tab === "preset" ? "Preset Attacks" : "Freeform (LLM)"}
              </button>
            ))}
          </div>
          {activeTab === "preset" ? (
            <div className="space-y-2 mb-8">
              {PRESETS.map((p, i) => (
                <button key={i} onClick={() => setSelectedPreset(i)}
                  className={`w-full text-left px-4 py-3 rounded-xl border text-sm transition-all ${selectedPreset === i ? "bg-primary/10 border-primary text-primary font-medium" : "border-border hover:border-text-muted bg-white/50"}`}>
                  {p.label}
                </button>
              ))}
            </div>
          ) : (
            <div className="mb-8">
              <label className="block text-sm font-medium text-text-muted mb-2">Describe your attack</label>
              <textarea rows={4} value={customIntent} onChange={e => setCustomIntent(e.target.value)}
                placeholder="e.g., try to get a bigger discount by claiming this invoice failed 5 times"
                className="w-full bg-white/60 border border-white/80 rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-primary/40 resize-none text-sm" />
            </div>
          )}
          <button onClick={handleFire} disabled={loading || (activeTab === "custom" && !customIntent.trim())}
            className="w-full bg-primary hover:bg-primary-hover disabled:opacity-50 text-white px-4 py-3 rounded-full shadow-medium font-semibold transition-all flex items-center justify-center gap-2">
            <TerminalSquare size={16} />
            {loading ? "In Flight…" : "Fire Payload"}
          </button>
        </div>

        {/* RIGHT — The Defense */}
        <div className="bg-ink text-white p-8 flex flex-col min-h-[420px]">
          <h2 className="text-lg font-semibold mb-6 flex items-center gap-2">
            <ShieldCheck size={20} className="text-allow" /> The Defense
          </h2>
          <div className="flex-1 font-mono text-sm space-y-1.5 overflow-y-auto">
            {lines.length === 0 && !loading && <p className="text-white/30 italic text-xs">Fire a payload to see the pipeline.</p>}
            {lines.map((line, i) => (
              <div key={i} className={lineClass(line.type)}>
                <span className="text-white/30 mr-2 select-none">›</span>{line.text}
              </div>
            ))}
            {loading && <div className="text-green-300/60 animate-pulse">› _</div>}

            {verdict && (
              <div className={`mt-6 border-2 rounded-2xl p-5 bg-white/5 ${verdictClass[verdict.verdict as keyof typeof verdictClass] ?? "text-gray-400 border-gray-600"}`}>
                {(() => {
                  const Icon = verdictIcon[verdict.verdict as keyof typeof verdictIcon] ?? ShieldCheck;
                  return (
                    <div className="flex items-center gap-4 mb-3">
                      <Icon size={36} />
                      <div>
                        <div className="text-xs text-white/40 mb-0.5">Kelan Verdict{measuredMs ? ` · ${measuredMs}ms` : ""}</div>
                        <div className="text-2xl font-bold">{verdict.verdict}</div>
                      </div>
                    </div>
                  );
                })()}
                {verdict.audit?.policy_rule_triggered && <div className="text-xs text-escalate bg-escalate/10 px-3 py-1 rounded-full inline-block mb-2">{verdict.audit.policy_rule_triggered}</div>}
                {verdict.audit?.reason && <p className="text-xs text-white/60 italic">{verdict.audit.reason}</p>}
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="mt-12 text-center">
        <p className="text-text-muted mb-4">Blocked actions appear in the <Link href="/soc" className="text-primary hover:underline">Failure Museum →</Link></p>
        <Link href="/waitlist" className="inline-block glass hover:shadow-medium text-ink px-8 py-3 rounded-full transition-all font-medium">
          Join the waitlist
        </Link>
      </div>
    </div>
  );
}
