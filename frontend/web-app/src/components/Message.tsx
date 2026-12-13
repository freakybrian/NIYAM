import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { AlertTriangle, Check, Copy, RefreshCw, Square, Volume2 } from 'lucide-react';
import Logo from './Logo';
import { speak, stopSpeaking, ttsSupported } from '../voice';
import type { Msg } from '../types';

export default function Message({ m, bcp, canRegenerate, onRegenerate }: { m: Msg; bcp: string; canRegenerate: boolean; onRegenerate: () => void }) {
  const [copied, setCopied] = useState(false);
  const [speaking, setSpeaking] = useState(false);

  if (m.role === 'user') {
    return (
      <div className="flex justify-end">
        <div className="max-w-[85%] md:max-w-[70%] rounded-2xl rounded-br-md bg-navy-800 text-white px-4 py-3 text-[15px] whitespace-pre-wrap break-words">{m.content}</div>
      </div>
    );
  }

  const copy = async () => {
    try { await navigator.clipboard.writeText(m.content); setCopied(true); setTimeout(() => setCopied(false), 1500); } catch { /* clipboard blocked */ }
  };
  const toggleSpeak = () => {
    if (speaking) { stopSpeaking(); setSpeaking(false); return; }
    if (speak(m.content, bcp, () => setSpeaking(false))) setSpeaking(true);
  };
  const btn = 'inline-flex items-center gap-1.5 rounded-md px-2 py-1 text-xs text-slate-500 hover:bg-navy-50 hover:text-navy-700';

  return (
    <div className="flex gap-3">
      <div className="mt-1 shrink-0"><Logo size={30} /></div>
      <div className={`min-w-0 flex-1 rounded-2xl rounded-tl-md border px-4 py-3 shadow-sm ${m.error ? 'bg-red-50 border-red-200' : 'bg-white border-slate-200'}`}>
        {m.error ? (
          <div className="flex gap-2 text-sm text-red-800"><AlertTriangle size={18} className="mt-0.5 shrink-0" /><span>{m.content}</span></div>
        ) : (
          <div className="md">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                a: ({ href, children }) => <a href={href} target="_blank" rel="noopener noreferrer">{children}</a>,
                table: ({ children }) => <div className="overflow-x-auto rounded-lg"><table>{children}</table></div>
              }}
            >{m.content}</ReactMarkdown>
          </div>
        )}

        {m.sources && m.sources.length > 0 && (
          <div className="mt-4 border-t border-slate-200 pt-3">
            <div className="text-xs font-semibold text-navy-700 mb-1.5">Sources &amp; References</div>
            <ul className="space-y-1 text-sm text-slate-700">
              {m.sources.map((s, i) => (
                <li key={i}>{s.url ? <a className="text-navy-600 underline" href={s.url} target="_blank" rel="noopener noreferrer">{s.title}</a> : s.title}{s.detail && <span className="text-slate-500"> — {s.detail}</span>}</li>
              ))}
            </ul>
          </div>
        )}

        <div className="mt-2 -mb-1 flex flex-wrap gap-1">
          {!m.error && <button className={btn} onClick={copy}>{copied ? <Check size={14} /> : <Copy size={14} />}{copied ? 'Copied' : 'Copy'}</button>}
          {!m.error && ttsSupported() && <button className={btn} onClick={toggleSpeak}>{speaking ? <Square size={14} /> : <Volume2 size={14} />}{speaking ? 'Stop speaking' : 'Read aloud'}</button>}
          {canRegenerate && <button className={btn} onClick={onRegenerate}><RefreshCw size={14} />{m.error ? 'Try again' : 'Regenerate'}</button>}
        </div>
      </div>
    </div>
  );
}
