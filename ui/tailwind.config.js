/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#171717",
        paper: "#f6f2ea",
        accent: "#dd6b20",
        moss: "#3f5c4a",
        slate: "#44505d",
      },
      fontFamily: {
        display: ["Space Grotesk", "sans-serif"],
        body: ["IBM Plex Sans", "sans-serif"],
        mono: ["IBM Plex Mono", "monospace"],
      },
      boxShadow: {
        card: "0 18px 60px rgba(38, 30, 18, 0.12)",
      },
    },
  },
  plugins: [],
};
