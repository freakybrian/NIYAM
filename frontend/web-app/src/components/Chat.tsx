import { useEffect, useRef, useState } from 'react';
import { Loader2, Mic, MicOff, SendHorizonal, X } from 'lucide-react';
import Message from './Message';
import Logo from './Logo';
import { bcpFor } from '../languages';
import { getRecognition } from '../voice';
import type { Conv } from '../types';

const SUGGESTIONS = [
  'Explain the PM Surya Ghar loan process.',
  'What are the RBI guidelines for KYC compliance?',
  'Explain the process for handling a suspected mule account.',
  'What documents are required for a home loan?',
  'Explain the latest applicable digital banking fraud precautions.'
];
const MAX = 2000;

function greeting() {
  const h = new Date().getHours();
  return h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening';
}

type Props = { conv: Conv | null; loading: boolean; lang: string; online: boolean | null; onSend: (q: string) => void; onRegenerate: () => void };

export default function Chat({ conv, loading, lang, online, onSend, onRegenerate }: Props) {
  const [text, setText] = useState('');
  const [listening, setListening] = useState(false);
  const [voiceMsg, setVoiceMsg] = useState('');
  const rec = useRef<any>(null);
  const end = useRef<HTMLDivElement>(null);
  const area = useRef<HTMLTextAreaElement>(null);
  const bcp = bcpFor(lang);
  const msgs = conv?.messages ?? [];

  useEffect(() => { end.current?.scrollIntoView({ behavior: 'smooth' }); }, [msgs.length, loading, conv?.id]);
  useEffect(() => { rec.current?.stop(); setText(''); }, [conv?.id]);
  useEffect(() => {
    const a = area.current; if (!a) return;
    a.style.height = 'auto'; a.style.height = Math.min(a.scrollHeight, 180) + 'px';
  }, [text]);

  const submit = (q = text) => {
    const v = q.trim();
    if (!v || loading) return;
    rec.current?.stop();
    onSend(v); setText(''); setVoiceMsg('');
  };

  const toggleMic = () => {
    if (listening) { rec.current?.stop(); return; }
    const SR = getRecognition();
    if (!SR) { setVoiceMsg('Voice input is not supported in this browser. Use Chrome or Edge, or type your question.'); return; }
    const r = new SR();
    r.lang = bcp; r.interimResults = true; r.continuous = false;
    const base = text.trim();
    r.onresult = (e: any) => {
      let t = '';
      for (let i = 0; i < e.results.length; i++) t += e.results[i][0].transcript;
      setText((base ? base + ' ' : '') + t);
    };
    r.onerror = (e: any) => {
      setVoiceMsg(e.error === 'not-allowed' || e.error === 'service-not-allowed' ? 'Microphone permission was denied. Allow it in the browser address bar and try again.'
        : e.error === 'no-speech' ? 'No speech detected. Try again.' : e.error === 'language-not-supported' ? 'This browser does not support voice input for the selected language.' : `Voice input error: ${e.error}`);
      setListening(false);
    };
    r.onend = () => { setListening(false); area.current?.focus(); };
    setVoiceMsg(''); rec.current = r;
    try { r.start(); setListening(true); } catch { setVoiceMsg('Could not start the microphone.'); }
  };

  return (
    <div className="flex h-full flex-col">
      <div className="flex-1 overflow-y-auto">
        <div className="mx-auto max-w-3xl px-4 py-6 space-y-5">
          {msgs.length === 0 ? (
            <div className="pt-6 md:pt-14">
              <Logo size={52} />
              <h1 className="mt-5 text-2xl md:text-3xl font-semibold text-navy-800">{greeting()}. How can NIYAM assist you today?</h1>
              <p className="mt-2 max-w-xl text-slate-600">Your intelligent banking companion for policies, procedures, regulatory guidance and decision support.</p>
              <div className="mt-7 grid gap-2.5 sm:grid-cols-2">
                {SUGGESTIONS.map(s => (
                  <button key={s} onClick={() => submit(s)} disabled={loading} className="text-left rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-700 hover:border-navy-300 hover:bg-navy-50 transition-colors">{s}</button>
                ))}
              </div>
              <p className="mt-4 text-xs text-slate-500">These are example prompts. Answers depend on the documents currently loaded in the knowledge base.</p>
            </div>
          ) : msgs.map((m, i) => (
            <Message key={m.id} m={m} bcp={bcp} canRegenerate={!loading && i === msgs.length - 1 && m.role === 'assistant'} onRegenerate={onRegenerate} />
          ))}
          {loading && (
            <div className="flex items-center gap-3 text-sm text-slate-500"><Logo size={30} /><span className="inline-flex items-center gap-2 rounded-full bg-white border border-slate-200 px-3 py-1.5"><Loader2 size={14} className="animate-spin" /> NIYAM is searching the knowledge base…</span></div>
          )}
          <div ref={end} />
        </div>
      </div>

      <div className="border-t border-slate-200 bg-white/80 backdrop-blur px-4 pt-3 pb-3">
        <div className="mx-auto max-w-3xl">
          {online === false && <p className="mb-2 text-xs text-red-700">Backend is offline — messages will fail until it is started.</p>}
          {voiceMsg && <p role="alert" className="mb-2 text-xs text-amber-700">{voiceMsg}</p>}
          <div className={`flex items-end gap-1 rounded-2xl border bg-white px-2 py-2 shadow-sm ${listening ? 'border-red-400 ring-2 ring-red-100' : 'border-slate-300 focus-within:border-navy-500'}`}>
            <textarea ref={area} rows={1} value={text} maxLength={MAX} onChange={e => setText(e.target.value)}
              onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); submit(); } }}
              placeholder={listening ? 'Listening… speak now' : 'Ask NIYAM about a policy, circular or procedure'}
              className="flex-1 resize-none bg-transparent px-2 py-1.5 text-[15px] outline-none placeholder:text-slate-400" aria-label="Your question" />
            {text && <button onClick={() => setText('')} className="p-2 text-slate-400 hover:text-slate-700" aria-label="Clear input"><X size={18} /></button>}
            <button onClick={toggleMic} className={`p-2 rounded-lg ${listening ? 'bg-red-100 text-red-700' : 'text-slate-500 hover:bg-navy-50 hover:text-navy-700'}`} aria-label={listening ? 'Stop voice input' : 'Start voice input'} aria-pressed={listening}>{listening ? <MicOff size={18} /> : <Mic size={18} />}</button>
            <button onClick={() => submit()} disabled={!text.trim() || loading} className="p-2 rounded-lg bg-navy-800 text-white disabled:bg-slate-300 hover:bg-navy-700" aria-label="Send"><SendHorizonal size={18} /></button>
          </div>
          <p className="mt-2 text-center text-[11px] text-slate-500">Prototype. Review answers against official documents. Do not enter customer or sensitive data; conversations are stored only in this browser.</p>
        </div>
      </div>
    </div>
  );
}
