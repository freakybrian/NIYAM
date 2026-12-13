import { BookOpen, Info, MessageSquarePlus, Radar, Settings, Trash2, UserRound, X } from 'lucide-react';
import Logo from './Logo';
import { LANGS } from '../languages';
import { APP_VERSION } from '../config';
import type { Conv, Page } from '../types';

type Props = {
  page: Page; setPage: (p: Page) => void; convs: Conv[]; activeId: string | null;
  onSelect: (id: string) => void; onNew: () => void; onDelete: (id: string) => void;
  lang: string; setLang: (l: string) => void; open: boolean; onClose: () => void;
};

export default function Sidebar({ page, setPage, convs, activeId, onSelect, onNew, onDelete, lang, setLang, open, onClose }: Props) {
  const nav = [
    { id: 'knowledge', label: 'Knowledge Base', icon: BookOpen },
    { id: 'regulatory', label: 'Regulatory Updates', icon: Radar },
    { id: 'about', label: 'About NIYAM', icon: Info },
    { id: 'settings', label: 'Settings', icon: Settings }
  ] as const;
  const item = (active: boolean) =>
    `w-full flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors ${active ? 'bg-white/15 text-white' : 'text-navy-100 hover:bg-white/10'}`;

  return (
    <>
      {open && <div className="fixed inset-0 z-30 bg-black/40 md:hidden" onClick={onClose} />}
      <aside className={`fixed md:static z-40 inset-y-0 left-0 w-72 shrink-0 bg-navy-800 text-white flex flex-col transition-transform ${open ? 'translate-x-0' : '-translate-x-full'} md:translate-x-0`}>
        <div className="flex items-center gap-3 px-5 py-5">
          <Logo size={38} />
          <div className="leading-tight">
            <div className="text-xl font-semibold tracking-wide">NIYAM</div>
            <div className="text-[11px] text-navy-200">Your Intelligent Banking Companion</div>
          </div>
          <button className="ml-auto md:hidden text-navy-200" onClick={onClose} aria-label="Close menu"><X size={20} /></button>
        </div>

        <div className="px-3">
          <button onClick={onNew} className="w-full flex items-center gap-3 rounded-lg bg-sky2-400 text-navy-900 font-medium px-3 py-2.5 text-sm hover:bg-sky2-200 transition-colors">
            <MessageSquarePlus size={18} /> New Conversation
          </button>
        </div>

        <div className="mt-5 px-5 text-xs font-medium text-navy-300">Chat History</div>
        <nav className="mt-2 flex-1 overflow-y-auto px-3 space-y-0.5" aria-label="Chat history">
          {convs.length === 0 && <p className="px-3 py-2 text-xs text-navy-300">Your conversations will appear here.</p>}
          {convs.map(c => (
            <div key={c.id} className={`group flex items-center rounded-lg ${page === 'chat' && c.id === activeId ? 'bg-white/15' : 'hover:bg-white/10'}`}>
              <button onClick={() => onSelect(c.id)} className="flex-1 text-left truncate px-3 py-2 text-sm text-navy-50">{c.title}</button>
              <button onClick={() => onDelete(c.id)} className="p-2 text-navy-300 hover:text-white md:opacity-0 md:group-hover:opacity-100 focus:opacity-100" aria-label={`Delete conversation ${c.title}`}><Trash2 size={14} /></button>
            </div>
          ))}
        </nav>

        <div className="px-3 pt-3 space-y-0.5 border-t border-white/10">
          {nav.map(n => (
            <button key={n.id} onClick={() => setPage(n.id)} className={item(page === n.id)}><n.icon size={18} /> {n.label}</button>
          ))}
        </div>

        <div className="m-3 rounded-xl bg-white/10 p-3 space-y-2">
          <div className="flex items-center gap-3">
            <div className="h-9 w-9 rounded-full bg-navy-600 grid place-items-center"><UserRound size={18} /></div>
            <div className="leading-tight"><div className="text-sm font-medium">Bank Employee</div><div className="text-[11px] text-navy-200">Profile placeholder</div></div>
          </div>
          <label className="block text-[11px] text-navy-200" htmlFor="lang">Language preference</label>
          <select id="lang" value={lang} onChange={e => setLang(e.target.value)} className="w-full rounded-md bg-navy-900 border border-white/20 text-sm px-2 py-1.5">
            {LANGS.map(l => <option key={l.code} value={l.code}>{l.label}</option>)}
          </select>
          <div className="text-[11px] text-navy-300">Version {APP_VERSION}</div>
        </div>
      </aside>
    </>
  );
}
