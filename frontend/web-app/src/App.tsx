import { useCallback, useEffect, useState } from 'react';
import { Menu } from 'lucide-react';
import Sidebar from './components/Sidebar';
import Chat from './components/Chat';
import Knowledge from './pages/Knowledge';
import Regulatory from './pages/Regulatory';
import About from './pages/About';
import SettingsPage from './pages/SettingsPage';
import { ask, checkBackend } from './api';
import { stopSpeaking } from './voice';
import type { Conv, Msg, Page } from './types';

const KEY = 'niyam.conversations.v1';
const LANG_KEY = 'niyam.lang';
const uid = () => Math.random().toString(36).slice(2) + Date.now().toString(36);

function load(): Conv[] {
  try { const v = JSON.parse(localStorage.getItem(KEY) || '[]'); return Array.isArray(v) ? v : []; } catch { return []; }
}

export default function App() {
  const [page, setPage] = useState<Page>('chat');
  const [convs, setConvs] = useState<Conv[]>(load);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [lang, setLangState] = useState(() => localStorage.getItem(LANG_KEY) || 'en');
  const [online, setOnline] = useState<boolean | null>(null);
  const [menu, setMenu] = useState(false);

  useEffect(() => { try { localStorage.setItem(KEY, JSON.stringify(convs.slice(0, 50))); } catch { /* storage full */ } }, [convs]);
  useEffect(() => {
    let live = true;
    const tick = () => checkBackend().then(ok => live && setOnline(ok));
    tick(); const t = setInterval(tick, 15000);
    return () => { live = false; clearInterval(t); };
  }, []);

  const setLang = (l: string) => { setLangState(l); localStorage.setItem(LANG_KEY, l); };
  const active = convs.find(c => c.id === activeId) ?? null;

  const append = useCallback((id: string, m: Msg) =>
    setConvs(c => c.map(x => x.id === id ? { ...x, messages: [...x.messages, m], updated: Date.now() } : x)), []);

  const run = useCallback(async (id: string, q: string) => {
    setLoading(true);
    try {
      const r = await ask(q);
      append(id, { id: uid(), role: 'assistant', content: r.answer, sources: r.sources, ts: Date.now() });
      setOnline(true);
    } catch (e) {
      append(id, { id: uid(), role: 'assistant', content: (e as Error).message, error: true, ts: Date.now() });
    } finally { setLoading(false); }
  }, [append]);

  const send = (q: string) => {
    if (loading) return;
    const um: Msg = { id: uid(), role: 'user', content: q, ts: Date.now() };
    let id = activeId;
    if (!id) {
      id = uid(); setActiveId(id);
      setConvs(c => [{ id: id!, title: q.slice(0, 48), messages: [um], updated: Date.now() }, ...c]);
    } else append(id, um);
    run(id, q);
  };

  // The backend answers one question at a time, so regenerate re-sends the last question.
  const regenerate = () => {
    if (!active || loading) return;
    const msgs = active.messages; const prev = msgs[msgs.length - 2];
    if (msgs[msgs.length - 1]?.role !== 'assistant' || prev?.role !== 'user') return;
    setConvs(c => c.map(x => x.id === active.id ? { ...x, messages: msgs.slice(0, -1) } : x));
    run(active.id, prev.content);
  };

  const go = (p: Page) => { setPage(p); setMenu(false); };
  const newConv = () => { stopSpeaking(); setActiveId(null); go('chat'); };
  const select = (id: string) => { stopSpeaking(); setActiveId(id); go('chat'); };
  const del = (id: string) => { setConvs(c => c.filter(x => x.id !== id)); if (id === activeId) setActiveId(null); };

  const titles: Record<Page, string> = { chat: active?.title ?? 'New conversation', knowledge: 'Knowledge Base', regulatory: 'Regulatory Updates', about: 'About NIYAM', settings: 'Settings' };

  return (
    <div className="flex h-full">
      <Sidebar page={page} setPage={go} convs={convs} activeId={activeId} onSelect={select} onNew={newConv} onDelete={del} lang={lang} setLang={setLang} open={menu} onClose={() => setMenu(false)} />
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center gap-3 border-b border-slate-200 bg-white px-4 py-3">
          <button className="md:hidden text-navy-800" onClick={() => setMenu(true)} aria-label="Open menu"><Menu size={22} /></button>
          <div className="min-w-0 flex-1 truncate text-sm font-medium text-navy-800">{titles[page]}</div>
          <div className="flex items-center gap-2 text-xs text-slate-600" role="status" aria-live="polite">
            <span className={`h-2.5 w-2.5 rounded-full ${online === null ? 'bg-slate-300' : online ? 'bg-emerald-500' : 'bg-red-500'}`} />
            {online === null ? 'Checking backend…' : online ? 'Backend connected' : 'Backend offline'}
          </div>
        </header>
        <main className="min-h-0 flex-1 overflow-y-auto">
          {page === 'chat' && <Chat conv={active} loading={loading} lang={lang} online={online} onSend={send} onRegenerate={regenerate} />}
          {page === 'knowledge' && <Knowledge />}
          {page === 'regulatory' && <Regulatory />}
          {page === 'about' && <About />}
          {page === 'settings' && <SettingsPage lang={lang} setLang={setLang} onClear={() => { setConvs([]); setActiveId(null); }} />}
        </main>
      </div>
    </div>
  );
}
