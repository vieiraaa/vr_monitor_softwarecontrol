import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        success: "#30D158",
        warning: "#FF9F0A",
        critical: "#FF453A",
        info: "#0A84FF",
        "text-primary": "var(--text-primary)",
        "text-secondary": "var(--text-secondary)",
        "text-tertiary": "var(--text-tertiary)",
        "bg-base": "var(--bg-base)",
      },
      borderRadius: {
        sm: "12px",
        md: "16px",
        lg: "24px",
        xl: "32px",
      },
      backdropBlur: {
        card: "40px",
        navbar: "20px",
      },
      boxShadow: {
        card: "0 8px 32px rgba(0,0,0,0.12)",
        glow: "0 0 24px rgba(10,132,255,0.15)",
      },
      transitionTimingFunction: {
        standard: "cubic-bezier(0.4, 0, 0.2, 1)",
      },
      fontFamily: {
        sans: [
          "-apple-system",
          "BlinkMacSystemFont",
          "'SF Pro Text'",
          "Inter",
          "sans-serif",
        ],
      },
    },
  },
  plugins: [],
};

export default config;
