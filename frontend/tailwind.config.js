/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#f4f3ff',
          100: '#e8e5ff',
          200: '#d3ceff',
          300: '#b4a9ff',
          400: '#8e79ff',
          500: '#6c5ce7',
          600: '#5b5fc7',
          700: '#4c4bb0',
          800: '#3f3d90',
          900: '#343374',
          950: '#21204d',
        },
      },
    },
  },
  plugins: [],
}
