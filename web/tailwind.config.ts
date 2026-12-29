import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#fff4ed",
          100: "#ffe6d5",
          400: "#fb823c",
          500: "#f26119",
          600: "#db4b0e",
          700: "#b6370d",
        },
        surface: {
          950: "#090b10",
          900: "#0f131c",
          850: "#151a26",
          800: "#1d2433",
        },
      },
    },
  },
  plugins: [],
};

export default config;
