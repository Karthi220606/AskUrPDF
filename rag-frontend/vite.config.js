import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Forwards /api/* to FastAPI, so the backend needs no CORS setup in development.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});
