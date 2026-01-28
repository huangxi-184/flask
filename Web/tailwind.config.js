/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      // 适配一加11屏幕分辨率
      screens: {
        'oneplus-11': '1080px',
      },
      // 移动端优化
      fontSize: {
        'sm': '0.875rem',
        'base': '1rem',
        'lg': '1.125rem',
      },
    },
  },
  plugins: [],
}