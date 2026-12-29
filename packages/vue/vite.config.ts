/// <reference types="vitest/config" />
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [vue()],
  build: {
    lib: { entry: "src/index.ts", formats: ["es", "cjs"], fileName: (f) => (f === "es" ? "index.js" : "index.cjs") },
    rollupOptions: { external: ["vue"] },
    cssCodeSplit: false,
  },
  test: { pool: "vmThreads", maxWorkers: 2, environment: "jsdom", include: ["test/**/*.test.ts", "src/**/*.test.ts"], setupFiles: ["test/setup.ts"] },
});
