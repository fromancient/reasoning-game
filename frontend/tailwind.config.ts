import type { Config } from "tailwindcss"

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Backgrounds - Modern Cyberpunk
        background: {
          deep: "#0A0A0F",
          surface: "#111118",
          elevated: "#1A1A24"
        },
        // Accents - Electric Action Film
        accent: {
          primary: "#00D4FF",     // Electric Cyan
          "primary-hover": "#33E0FF",
          secondary: "#00FF88",   // Neon Green
          "secondary-hover": "#33FF99"
        },
        // Status - High-Energy
        status: {
          warning: "#FF6B35",     // Electric Orange
          error: "#FF4757"        // Neon Red
        },
        // Text
        text: {
          primary: "#E5E7EB",
          secondary: "#9CA3AF",
          muted: "#6B7280"
        },
        // Borders
        border: {
          primary: "#111827",
          secondary: "#1F2937"
        }
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Fira Code", "Menlo", "monospace"]
      },
      animation: {
        "glow-arcane": "glow-arcane 2s ease-in-out infinite alternate",
        "glow-mythic": "glow-mythic 2s ease-in-out infinite alternate",
        "fade-in": "fade-in 0.2s ease-out",
        "slide-up": "slide-up 0.25s cubic-bezier(0.16, 1, 0.3, 1)",
        "pulse-slow": "pulse-slow 2s ease-in-out infinite",
        "shimmer": "shimmer 2s ease-in-out infinite",
        "gradient-shift": "gradient-shift 20s ease-in-out infinite"
      },
      keyframes: {
        "glow-arcane": {
          "0%": { boxShadow: "0 0 0 0 rgba(0, 212, 255, 0.5)" },
          "100%": { boxShadow: "0 0 0 12px rgba(0, 212, 255, 0)" }
        },
        "glow-mythic": {
          "0%": { boxShadow: "0 0 0 0 rgba(0, 255, 136, 0.5)" },
          "100%": { boxShadow: "0 0 0 12px rgba(0, 255, 136, 0)" }
        },
        "fade-in": {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" }
        },
        "slide-up": {
          "0%": { opacity: "0", transform: "translateY(10px)" },
          "100%": { opacity: "1", transform: "translateY(0)" }
        },
        "pulse-slow": {
          "0%, 100%": { opacity: "0.4" },
          "50%": { opacity: "0.9" }
        },
        "shimmer": {
          "0%": { transform: "translateX(-100%)" },
          "100%": { transform: "translateX(100%)" }
        },
        "gradient-shift": {
          "0%, 100%": {
            backgroundPosition: "0% 50%"
          },
          "50%": {
            backgroundPosition: "100% 50%"
          }
        }
      },
      boxShadow: {
        'arcane': '0 0 18px rgba(0, 212, 255, 0.45)',
        'mythic': '0 0 18px rgba(0, 255, 136, 0.45)',
        'cosmic': '0 0 24px rgba(0, 212, 255, 0.25)'
      },
      scrollbar: {
        thin: '4px',
      }
    },
  },
  plugins: [
    function({ addUtilities }: any) {
      addUtilities({
        '.scrollbar-thin': {
          'scrollbar-width': 'thin',
        },
        '.scrollbar-thumb-accent-primary\\/30': {
          'scrollbar-color': 'rgba(0, 212, 255, 0.3) #111118',
        },
        '.scrollbar-track-background-surface': {
          'scrollbar-track-color': '#111118',
        },
      })
    }
  ],
}
export default config
