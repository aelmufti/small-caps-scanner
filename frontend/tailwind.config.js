/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        mono: ['"JetBrains Mono"', '"Space Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
        sans: ['"Space Grotesk"', '"Inter"', 'system-ui', 'sans-serif'],
      },
      colors: {
        bone: '#f4f1ea',
        ink: '#0a0a0a',
        brut: {
          yellow: '#fde047',
          pink: '#ec4899',
          cyan: '#22d3ee',
          lime: '#a3e635',
          orange: '#fb923c',
          red: '#ef4444',
        },
      },
      boxShadow: {
        'brut': '4px 4px 0 0 #0a0a0a',
        'brut-sm': '2px 2px 0 0 #0a0a0a',
        'brut-lg': '8px 8px 0 0 #0a0a0a',
        'brut-hover': '6px 6px 0 0 #0a0a0a',
      },
    },
  },
  plugins: [],
}
