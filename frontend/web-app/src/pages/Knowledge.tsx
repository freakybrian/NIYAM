import { useEffect, useState } from 'react';
import { FileText, Loader2, PlugZap } from 'lucide-react';
import { listDocuments } from '../api';
import type { KbDoc } from '../types';

export default function Knowledge() {
  const [docs, setDocs] = useState<KbDoc[] | null | 'loading'>('loading');
  useEffect(() => { listDocuments().then(setDocs); }, []);
  return (
    <div className="mx-auto max-w-4xl px-4 py-8">
      <h1 className="text-2xl font-semibold text-navy-800">Knowledge Base</h1>
      <p className="mt-1 text-slate-600">Documents the assistant searches when answering your questions.</p>
      {docs === 'loading' && <p className="mt-8 flex items-center gap-2 text-slate-500"><Loader2 className="animate-spin" size={16} /> Loading documents…</p>}
      {docs === null && (
        <div className="mt-8 rounded-xl border border-amber-200 bg-amber-50 p-5 text-sm text-amber-900">
          <div className="flex items-center gap-2 font-medium"><PlugZap size={18} /> Document list needs a backend endpoint</div>
          <p className="mt-2">The backend does not currently expose a document list, so no documents are shown. NIYAM does not guess file names. Add the small <code className="bg-amber-100 px-1 rounded">GET /documents</code> endpoint described in the README and this page will list the real documents automatically.</p>
        </div>
      )}
      {Array.isArray(docs) && (docs.length === 0 ? <p className="mt-8 text-slate-500">The backend returned no documents.</p> : (
        <>
          <p className="mt-6 text-sm text-slate-500">{docs.length} document{docs.length === 1 ? '' : 's'} available</p>
          <div className="mt-3 overflow-hidden rounded-xl border border-slate-200 bg-white">
            <table className="w-full text-sm">
              <thead className="bg-navy-50 text-navy-800 text-left"><tr><th className="px-4 py-2.5 font-semibold">Document</th><th className="px-4 py-2.5 font-semibold">Type</th><th className="px-4 py-2.5 font-semibold hidden sm:table-cell">Category</th><th className="px-4 py-2.5 font-semibold">Status</th></tr></thead>
              <tbody>
                {docs.map((d, i) => (
                  <tr key={i} className="border-t border-slate-100">
                    <td className="px-4 py-3"><span className="flex items-center gap-2"><FileText size={16} className="text-navy-500 shrink-0" />{d.name}</span></td>
                    <td className="px-4 py-3">{d.type ?? '—'}</td>
                    <td className="px-4 py-3 hidden sm:table-cell">{d.category ?? '—'}</td>
                    <td className="px-4 py-3"><span className="rounded-full bg-emerald-50 text-emerald-700 px-2 py-0.5 text-xs">Available</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      ))}
    </div>
  );
}
