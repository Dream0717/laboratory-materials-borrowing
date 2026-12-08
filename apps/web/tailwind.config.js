/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          bg: "#0F1418",
          panel: "#171E24",
          line: "#2A343C",
          mute: "#8B9AA5",
          text: "#E8EEF2",
        },
        optic: {
          DEFAULT: "#2BB673",
          dim: "#1F8A57",
          soft: "rgba(43, 182, 115, 0.16)",
        },
        barcode: {
          DEFAULT: "#E6B84A",
          soft: "rgba(230, 184, 74, 0.18)",
        },
      },
      fontFamily: {
        sans: ['"IBM Plex Sans"', "Segoe UI", "PingFang SC", "Microsoft YaHei", "sans-serif"],
        mono: ['"IBM Plex Mono"', "Consolas", "monospace"],
      },
      borderRadius: {
        panel: "12px",
        control: "10px",
      },
      boxShadow: {
        panel: "0 18px 40px rgba(0,0,0,0.28)",
      },
    },
  },
  plugins: [],
};