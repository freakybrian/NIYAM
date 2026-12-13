// Browser speech helpers (Web Speech API). Kept separate so Gemini Live can replace it later.
export const getRecognition = (): any => (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
export const ttsSupported = () => 'speechSynthesis' in window;

const plain = (t: string) => t.replace(/```[\s\S]*?```/g, ' ').replace(/[*#_`>|]/g, ' ').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/\s+/g, ' ').trim();

export function speak(text: string, lang: string, onEnd: () => void): boolean {
  if (!ttsSupported()) return false;
  const s = window.speechSynthesis;
  s.cancel();
  const u = new SpeechSynthesisUtterance(plain(text));
  u.lang = lang;
  const v = s.getVoices().find(v => v.lang.toLowerCase().startsWith(lang.slice(0, 2).toLowerCase()));
  if (v) u.voice = v;
  u.onend = onEnd; u.onerror = onEnd;
  s.speak(u);
  return true;
}
export const stopSpeaking = () => { if (ttsSupported()) window.speechSynthesis.cancel(); };
