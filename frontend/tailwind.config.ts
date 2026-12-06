import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        canvas: "#F8FAFC",
        surface: "#FFFFFF",
        subtle: "#F1F5F9",
        accent: {
          DEFAULT: "#0F766E",
          hover: "#115E59",
          soft: "#CCFBF1",
        },
        brand: {
          indigo: "#3730A3",
        },
      },
    },
  },
  plugins: [],
};

export default config;
