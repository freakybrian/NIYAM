/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: { 50:'#eef3fb',100:'#dce6f6',200:'#b9cdee',300:'#8aaae0',400:'#5a82cc',500:'#3a63b0',600:'#2a4d92',700:'#1d3a73',800:'#0b2a5b',900:'#071c40' },
        sky2: { 50:'#f0f8ff',100:'#e0f1fe',200:'#bae3fd',400:'#5ab9f5' }
      },
      fontFamily: { sans: ['"Segoe UI"', 'Inter', 'system-ui', 'Roboto', 'sans-serif'] }
    }
  },
  plugins: []
};
