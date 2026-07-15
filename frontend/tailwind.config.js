/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#eef2ff',
          100: '#e0e7ff',
          200: '#c7d2fe',
          300: '#a5b4fc',
          400: '#818cf8',
          500: '#6366f1', // Vibrant Electric Indigo
          600: '#4f46e5', // Deep Modern Royal Indigo
          700: '#4338ca',
          800: '#3730a3',
          900: '#312e81',
          950: '#1e1b4b',
        },
        accent: {
          orange: '#f97316',
          amber: '#f59e0b',
          emerald: '#10b981',
          teal: '#14b8a6',
          cyan: '#06b6d4',
          violet: '#8b5cf6',
          pink: '#ec4899',
          rose: '#f43f5e',
        },
        slate: {
          50: '#f8fafc',
          100: '#f1f5f9',
          150: '#eef2f6',
          200: '#e2e8f0',
          300: '#cbd5e1',
          400: '#94a3b8',
          450: '#7e8d9f',
          500: '#64748b',
          600: '#475569',
          650: '#3c4a5c',
          700: '#334155',
          800: '#1e293b',
          850: '#151e2f',
          900: '#0f172a',
          950: '#080c16',
        }
      },
      fontFamily: {
        sans: ['Outfit', 'Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
      animation: {
        'fade-in': 'fadeIn 0.25s cubic-bezier(0.16, 1, 0.3, 1)',
        'slide-up': 'slideUp 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
        'scale-in': 'scaleIn 0.2s cubic-bezier(0.16, 1, 0.3, 1)',
        'shimmer': 'shimmer 2s infinite linear',
        'pulse-slow': 'pulseSlow 6s infinite ease-in-out',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0', transform: 'translateY(6px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        slideUp: {
          '0%': { opacity: '0', transform: 'translateY(16px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        scaleIn: {
          '0%': { opacity: '0', transform: 'scale(0.97)' },
          '100%': { opacity: '1', transform: 'scale(1)' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        pulseSlow: {
          '0%, 100%': { opacity: '0.4', transform: 'scale(1)' },
          '50%': { opacity: '0.7', transform: 'scale(1.08)' },
        },
      },
      boxShadow: {
        'action': '0 4px 14px 0 rgba(99, 102, 241, 0.25)',
        'card': '0 8px 30px rgba(15, 23, 42, 0.05)',
        'card-dark': '0 12px 40px rgba(0, 0, 0, 0.6)',
        'glow-indigo': '0 0 30px rgba(99, 102, 241, 0.25)',
        'glow-orange': '0 0 30px rgba(249, 115, 22, 0.28)',
      },
    },
  },
  plugins: [],
}
