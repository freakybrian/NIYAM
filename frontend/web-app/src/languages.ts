export const LANGS = [
  { code: 'en', label: 'English', bcp: 'en-IN' },
  { code: 'hi', label: 'हिन्दी (Hindi)', bcp: 'hi-IN' },
  { code: 'mr', label: 'मराठी (Marathi)', bcp: 'mr-IN' },
  { code: 'gu', label: 'ગુજરાતી (Gujarati)', bcp: 'gu-IN' },
  { code: 'bn', label: 'বাংলা (Bengali)', bcp: 'bn-IN' },
  { code: 'ta', label: 'தமிழ் (Tamil)', bcp: 'ta-IN' },
  { code: 'te', label: 'తెలుగు (Telugu)', bcp: 'te-IN' },
  { code: 'kn', label: 'ಕನ್ನಡ (Kannada)', bcp: 'kn-IN' },
  { code: 'ml', label: 'മലയാളം (Malayalam)', bcp: 'ml-IN' }
] as const;
export const bcpFor = (code: string) => LANGS.find(l => l.code === code)?.bcp ?? 'en-IN';
