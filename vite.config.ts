import { createHash } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import { defineConfig, type Plugin } from "vite";

// Stable file names (no content hashes) so republishing the artifact replaces files instead of adding new ones.
const names = {
  entryFileNames: "assets/[name].js",
  chunkFileNames: "assets/[name].js",
  assetFileNames: "assets/[name][extname]",
};

const publicDir = "app/public";

/**
 * Emits sw.js, a service worker that caches every built file so the installed app works offline.
 * The cache name is a hash of the files' contents, so each deploy that changes them replaces the cache.
 */
function serviceWorker(): Plugin {
  return {
    name: "service-worker",
    apply: "build",
    generateBundle(_options, bundle) {
      const hash = createHash("sha256");
      const files = ["./"];
      for (const [fileName, output] of Object.entries(bundle).sort(([a], [b]) =>
        a.localeCompare(b),
      )) {
        files.push(fileName);
        hash.update(fileName);
        hash.update(output.type === "chunk" ? output.code : output.source);
      }
      for (const fileName of readdirSync(publicDir).sort()) {
        files.push(fileName);
        hash.update(fileName);
        hash.update(readFileSync(`${publicDir}/${fileName}`));
      }
      const cache = `sudoku-${hash.digest("hex").slice(0, 16)}`;
      this.emitFile({
        type: "asset",
        fileName: "sw.js",
        source: `const CACHE = ${JSON.stringify(cache)};
const FILES = ${JSON.stringify(files)};

self.addEventListener("install", (event) => {
  // cache: "reload" bypasses the HTTP cache, which could otherwise hand back the previous deploy's files.
  // skipWaiting lets a new version take over on the next load instead of after every window is closed.
  event.waitUntil(
    caches
      .open(CACHE)
      .then((cache) => cache.addAll(FILES.map((file) => new Request(file, { cache: "reload" }))))
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  event.respondWith(
    caches
      .match(event.request, { ignoreSearch: true })
      .then((cached) => cached ?? fetch(event.request)),
  );
});
`,
      });
    },
  };
}

export default defineConfig({
  root: "app",
  base: "./",
  plugins: [serviceWorker()],
  build: { outDir: "../dist", emptyOutDir: true, rolldownOptions: { output: names } },
  worker: { format: "es", rolldownOptions: { output: names } },
});
