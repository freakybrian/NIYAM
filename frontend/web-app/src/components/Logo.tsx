export default function Logo({ size = 36 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" aria-hidden="true">
      <rect width="40" height="40" rx="10" fill="#0b2a5b" />
      <path d="M11 29V11l18 18V11" stroke="#fff" strokeWidth="3.2" strokeLinecap="round" strokeLinejoin="round" fill="none" />
      <circle cx="29" cy="9.5" r="2.4" fill="#7dd3fc" />
    </svg>
  );
}
