import { API_URL } from './config';
import type { KbDoc, Source } from './types';

function normalizeSources(raw: unknown): Source[] | undefined {
  if (!Array.isArray(raw)) return undefined;
  const out: Source[] = [];
  for (const s of raw) {
    if (typeof s === 'string' && s.trim()) out.push({ title: s });
    else if (s && typeof s === 'object') {
      const o = s as Record<string, unknown>;
      const title = [o.title, o.name, o.document, o.source, o.file].find(v => typeof v === 'string') as string | undefined;
      if (!title) continue;
      const detail = typeof o.detail === 'string' ? o.detail : o.page != null ? `Page ${String(o.page)}` : undefined;
      const url = typeof o.url === 'string' && /^https?:\/\//.test(o.url) ? o.url : undefined;
      out.push({ title, detail, url });
    }
  }
  return out.length ? out : undefined;
}

/** POST /ask  { question }  ->  { answer, [sources] } */
export async function ask(question: string): Promise<{ answer: string; sources?: Source[] }> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}/ask`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question })
    });
  } catch {
    throw new Error(`Cannot reach the NIYAM backend at ${API_URL}. Start it with "uvicorn api:app --host 0.0.0.0 --port 8000" and make sure CORS allows this page (see README).`);
  }
  if (!res.ok) {
    let extra = '';
    try { extra = ` — ${JSON.stringify((await res.json()).detail ?? '').slice(0, 200)}`; } catch { /* ignore */ }
    throw new Error(`The backend returned an error (HTTP ${res.status})${extra}`);
  }
  let data: any;
  try { data = await res.json(); } catch { throw new Error('The backend response was not valid JSON.'); }
  if (typeof data?.answer !== 'string' || !data.answer.trim()) throw new Error('The backend response did not contain an "answer" field.');
  return { answer: data.answer, sources: normalizeSources(data.sources) };
}

/** Any HTTP response means the server is reachable; a network/CORS failure means it is not. */
export async function checkBackend(): Promise<boolean> {
  try {
    const ctl = new AbortController();
    const t = setTimeout(() => ctl.abort(), 4000);
    await fetch(`${API_URL}/`, { signal: ctl.signal });
    clearTimeout(t);
    return true;
  } catch { return false; }
}

/** Optional endpoint: GET /documents -> [{name,type,category?}] or ["file.pdf"]. Returns null if unavailable. */
export async function listDocuments(): Promise<KbDoc[] | null> {
  try {
    const res = await fetch(`${API_URL}/documents`);
    if (!res.ok) return null;
    const data = await res.json();
    const arr = Array.isArray(data) ? data : Array.isArray(data?.documents) ? data.documents : null;
    if (!arr) return null;
    return arr.map((d: any) => typeof d === 'string'
      ? { name: d.replace(/\.[^.]+$/, ''), type: (d.split('.').pop() || '').toUpperCase() }
      : { name: String(d.name ?? d.title ?? 'Untitled'), type: d.type ? String(d.type) : undefined, category: d.category ? String(d.category) : undefined });
  } catch { return null; }
}
