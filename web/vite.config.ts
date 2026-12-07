import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Plan section 5: CSP is a response header; `vite preview` sends it until UI-5.
const csp =
  "default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; connect-src 'self'";

// Same origin until the platform serves the console (UI-5). Not VITE_, so never inlined.
const proxy = { "/api": process.env.TESSERACT_PLATFORM_URL ?? "http://localhost:8080" };

export default defineConfig({
  plugins: [react(), tailwindcss()],
  // Never inline fonts or images as data: URLs: the CSP blocks them.
  build: { assetsInlineLimit: 0 },
  server: { proxy },
  preview: {
    host: "127.0.0.1",
    port: 4173,
    strictPort: true,
    proxy,
    headers: { "Content-Security-Policy": csp },
  },
});
