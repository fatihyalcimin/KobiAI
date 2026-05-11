/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        kobipurple: "#6348B4",
        kobinavy: "#000B5C",
        kobiborder: "#E6E8F2",
      },
      boxShadow: {
        soft: "0 20px 60px rgba(14, 17, 56, 0.08)",
      },
    },
  },
  plugins: [],
};
