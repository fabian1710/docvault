/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // Surfaces — clean off-white scale
        paper: {
          DEFAULT: "#FAFAF7", // page background
          pure: "#FFFFFF",    // cards / sidebar
          alt: "#F1F0EC",     // subtle hover / striped rows
          sunk: "#E8E6E0",    // pressed / inset bg
        },
        // Borders / hairlines
        line: {
          DEFAULT: "#E5E3DD",
          strong: "#0A0A0A",
        },
        // Text / borders (the only "dark" tone)
        ink: {
          DEFAULT: "#0A0A0A",
          2: "#525252",
          3: "#A3A3A3",
        },
        // Single muted blue for secondary chrome (header bars, slate badge)
        slate: {
          DEFAULT: "#5C6B85",
          light: "#8593AB",
          dark: "#3F4A5E",
        },
        // The single pop accent — coral red
        accent: {
          DEFAULT: "#E84A4A",
          light: "#FF6262",
          dark: "#C13838",
        },
      },
      fontFamily: {
        display: ['"Space Grotesk"', "Inter", "ui-sans-serif", "system-ui", "sans-serif"],
        body: ['"Inter"', "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ['"JetBrains Mono"', '"IBM Plex Mono"', "ui-monospace", "monospace"],
      },
      fontSize: {
        "2xs": ["0.625rem", { lineHeight: "1rem" }],
      },
      boxShadow: {
        // Hard offset — no blur, pure ink displacement
        brutal: "4px 4px 0px 0px #0A0A0A",
        "brutal-sm": "2px 2px 0px 0px #0A0A0A",
        "brutal-lg": "6px 6px 0px 0px #0A0A0A",
        "brutal-xl": "8px 8px 0px 0px #0A0A0A",
        "brutal-accent": "4px 4px 0px 0px #E84A4A",
        "brutal-slate": "4px 4px 0px 0px #5C6B85",
        "brutal-inset": "inset 3px 3px 0px 0px #0A0A0A",
        "brutal-inset-sm": "inset 2px 2px 0px 0px #0A0A0A",
      },
      borderWidth: {
        3: "3px",
      },
      spacing: {
        18: "4.5rem",
        sidebar: "248px",
      },
      letterSpacing: {
        "ultra": "0.18em",
      },
    },
  },
  plugins: [],
};
