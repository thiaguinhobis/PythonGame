import { defineConfig } from "vite";

export default defineConfig({
  // caminhos relativos: o build funciona no GitHub Pages e em qualquer subpasta
  base: "./",
  worker: { format: "es" },
  server: { host: true, port: 5173 },
  preview: { host: true, port: 4173 },
});
