import { defineConfig } from "vite";

// Stable file names (no content hashes) so republishing the artifact replaces files instead of adding new ones.
const names = {
  entryFileNames: "assets/[name].js",
  chunkFileNames: "assets/[name].js",
  assetFileNames: "assets/[name][extname]",
};

export default defineConfig({
  root: "app",
  base: "./",
  build: { outDir: "../dist", emptyOutDir: true, rolldownOptions: { output: names } },
  worker: { format: "es", rolldownOptions: { output: names } },
});
