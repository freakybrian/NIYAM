export type Source = { title: string; detail?: string; url?: string };
export type Msg = { id: string; role: 'user' | 'assistant'; content: string; sources?: Source[]; error?: boolean; ts: number };
export type Conv = { id: string; title: string; messages: Msg[]; updated: number };
export type Page = 'chat' | 'knowledge' | 'regulatory' | 'about' | 'settings';
export type KbDoc = { name: string; type?: string; category?: string };
