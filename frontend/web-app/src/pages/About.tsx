import { ArrowRight } from 'lucide-react';
import Logo from '../components/Logo';

const caps = [
  'Plain-language answers on policies, circulars, schemes and procedures',
  'Multilingual conversations, including mixed languages such as Hinglish',
  'Voice questions and spoken answers in supported browsers',
  'Answers grounded in the documents loaded into the knowledge base',
  'Open to every employee, not tied to a department or designation'
];
const arch = ['Employee question', 'React web app', 'FastAPI /ask', 'Semantic search over PDFs', 'Gemini answer engine', 'Answer in the web app'];
const roadmap = [
  { p: 'Now', t: 'Prototype', d: 'Chat over the existing knowledge base, browser voice, multilingual interface.' },
  { p: 'Phase 1', t: 'Regulatory monitoring', d: 'Track RBI, NPCI, Government of India and other regulators for new, amended and withdrawn instructions.' },
  { p: 'Next', t: 'Source citations', d: 'Show document and page references with every answer.' },
  { p: 'Next', t: 'Live voice', d: 'Real-time conversational voice using Gemini Live.' },
  { p: 'Later', t: 'More languages', d: 'Additional regional languages and deeper testing of each.' }
];

export default function About() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-8">
      <div className="flex items-center gap-4"><Logo size={56} /><div><h1 className="text-2xl font-semibold text-navy-800">NIYAM</h1><p className="text-slate-600">Natural-language Intelligence for Your Assistance &amp; Management</p></div></div>
      <p className="mt-6 text-lg leading-8 text-slate-700">NIYAM is a multilingual AI-powered banking knowledge and decision-support companion designed to help bank employees access relevant policies, regulatory instructions, operational guidelines and institutional knowledge through natural conversations.</p>

      <h2 className="mt-9 text-lg font-semibold text-navy-800">Purpose</h2>
      <p className="mt-2 text-slate-700">Bank employees work across a large and changing body of instructions. NIYAM lets them ask a question in their own words and language and get a clear answer, instead of searching through documents by hand.</p>

      <h2 className="mt-9 text-lg font-semibold text-navy-800">Key capabilities</h2>
      <ul className="mt-3 space-y-2">{caps.map(c => <li key={c} className="rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm text-slate-700">{c}</li>)}</ul>

      <h2 className="mt-9 text-lg font-semibold text-navy-800">Technology architecture</h2>
      <div className="mt-3 flex flex-wrap items-center gap-2 text-sm">
        {arch.map((a, i) => (<span key={a} className="flex items-center gap-2"><span className="rounded-lg bg-navy-800 text-white px-3 py-2">{a}</span>{i < arch.length - 1 && <ArrowRight size={16} className="text-navy-300" />}</span>))}
      </div>

      <h2 className="mt-9 text-lg font-semibold text-navy-800">Knowledge-grounded AI</h2>
      <p className="mt-2 text-slate-700">NIYAM does not answer from the model's memory alone. The backend first retrieves relevant passages from the bank's own documents, then asks Gemini to answer using them. The AI key stays on the server and is never sent to the browser. Answers should still be checked against the official document before action is taken.</p>

      <h2 className="mt-9 text-lg font-semibold text-navy-800">Roadmap</h2>
      <ol className="mt-3 space-y-3 border-l-2 border-navy-200 pl-5">
        {roadmap.map(r => (<li key={r.t}><div className="text-xs font-medium text-navy-500">{r.p}</div><div className="font-medium text-navy-800">{r.t}</div><div className="text-sm text-slate-600">{r.d}</div></li>))}
      </ol>
    </div>
  );
}
