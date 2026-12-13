import { LANGS } from '../languages';
import { API_URL } from '../config';

export default function SettingsPage({ lang, setLang, onClear }: { lang: string; setLang: (l: string) => void; onClear: () => void }) {
  return (
    <div className="mx-auto max-w-2xl px-4 py-8">
      <h1 className="text-2xl font-semibold text-navy-800">Settings</h1>
      <div className="mt-6 space-y-6">
        <div>
          <label htmlFor="s-lang" className="block text-sm font-medium text-slate-700">Language (voice input and read-aloud)</label>
          <select id="s-lang" value={lang} onChange={e => setLang(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2">
            {LANGS.map(l => <option key={l.code} value={l.code}>{l.label}</option>)}
          </select>
          <p className="mt-1 text-xs text-slate-500">Your question is sent to the backend exactly as typed. Voice quality depends on the languages installed in your browser.</p>
        </div>
        <div>
          <div className="text-sm font-medium text-slate-700">Backend URL</div>
          <code className="mt-1 block rounded-lg bg-slate-100 px-3 py-2 text-sm">{API_URL}</code>
          <p className="mt-1 text-xs text-slate-500">Change it with VITE_API_URL in the .env file, then restart the frontend.</p>
        </div>
        <div>
          <button onClick={() => { if (confirm('Delete all saved conversations from this browser?')) onClear(); }} className="rounded-lg border border-red-300 text-red-700 px-4 py-2 text-sm hover:bg-red-50">Delete all conversations</button>
        </div>
      </div>
    </div>
  );
}
