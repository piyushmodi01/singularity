import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [vue()],
  resolve: { alias: { vue: "vue/dist/vue.esm-bundler.js" } },
  define: { "process.env.NODE_ENV": "\"production\"", __VUE_OPTIONS_API__: true, __VUE_PROD_DEVTOOLS__: false, __VUE_PROD_HYDRATION_MISMATCH_DETAILS__: false },
  build: {
    outDir: "playground/dist",
    emptyOutDir: true,
    lib: { entry: "playground/main.ts", formats: ["iife"], name: "SgPlayground", fileName: () => "app.js" },
  },
});
