import { FilePlus2, FileEdit, FileX2, RefreshCw, Scale } from 'lucide-react';

const sources = ['Reserve Bank of India (RBI)', 'National Payments Corporation of India (NPCI)', 'Government of India', 'Other relevant financial regulators'];
const detects = [
  { icon: FilePlus2, t: 'New circulars', d: 'Newly issued instructions and master directions.' },
  { icon: FileEdit, t: 'Amendments', d: 'Changes made to existing instructions.' },
  { icon: FileX2, t: 'Withdrawals', d: 'Instructions that are superseded or withdrawn.' },
  { icon: RefreshCw, t: 'Updated guidelines', d: 'Revised guidance and clarifications.' }
];

export default function Regulatory() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-8">
      <div className="flex flex-wrap items-center gap-3">
        <h1 className="text-2xl font-semibold text-navy-800">Regulatory Updates</h1>
        <span className="rounded-full bg-amber-100 text-amber-800 px-3 py-1 text-xs font-medium">Regulatory monitoring module — Planned Phase 1</span>
      </div>
      <p className="mt-2 text-slate-600 max-w-2xl">Automated monitoring is not active in this prototype, and no live updates are shown. This page previews what the module will cover.</p>

      <h2 className="mt-8 text-lg font-semibold text-navy-800">Planned sources</h2>
      <div className="mt-3 grid gap-3 sm:grid-cols-2">
        {sources.map(s => <div key={s} className="flex items-center gap-3 rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm"><Scale size={18} className="text-navy-500" />{s}</div>)}
      </div>

      <h2 className="mt-8 text-lg font-semibold text-navy-800">What it will detect</h2>
      <div className="mt-3 grid gap-3 sm:grid-cols-2">
        {detects.map(d => (
          <div key={d.t} className="rounded-xl border border-dashed border-navy-200 bg-navy-50/50 p-4">
            <div className="flex items-center gap-2 font-medium text-navy-800"><d.icon size={18} />{d.t}</div>
            <p className="mt-1 text-sm text-slate-600">{d.d}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
