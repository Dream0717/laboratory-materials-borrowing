/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          bg: "#F4F7FA",
          panel: "rgba(255,255,255,0.72)",
          line: "rgba(15, 23, 32, 0.10)",
          mute: "#667685",
          text: "#152029",
        },
        optic: {
          DEFAULT: "#1FA066",
          dim: "#178554",
          soft: "rgba(31, 160, 102, 0.12)",
        },
        barcode: {
          DEFAULT: "#B8860B",
          soft: "rgba(184, 134, 11, 0.12)",
        },
      },
      fontFamily: {
        sans: ['"IBM Plex Sans"', "Segoe UI", "PingFang SC", "Microsoft YaHei", "sans-serif"],
        mono: ['"IBM Plex Mono"', "Consolas", "monospace"],
      },
      borderRadius: {
        panel: "18px",
        control: "12px",
      },
      boxShadow: {
        panel: "0 18px 40px rgba(21, 32, 41, 0.08)",
      },
    },
  },
  plugins: [],
};