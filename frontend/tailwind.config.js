/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#1A2027',
        paper: '#EEF0EA',
        accent: '#2C5F6F',
        warn: '#8A5A22',
      },
    },
  },
  plugins: [],
}
