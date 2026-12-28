import { fileURLToPath, URL } from "node:url";

import vue from "@vitejs/plugin-vue";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) }
  },
  server: {
    host: true,
    port: 8080,
    proxy: {
      "/api": { target: "http://webserver:5000", changeOrigin: true },
      "/socket.io": {
        target: "http://webserver:5000",
        changeOrigin: true,
        ws: true
      }
    }
  },
  test: {
    environment: "jsdom",
    setupFiles: ["./tests/setup.js"]
  }
});
