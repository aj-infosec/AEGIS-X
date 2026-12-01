import { build } from "esbuild";
import { copyFile, mkdir } from "node:fs/promises";
import { buildOptions } from "./esbuild.config.mjs";

await mkdir("dist", { recursive: true });

await build({
  ...buildOptions,
  minify: true,
  sourcemap: false
});

await copyFile("index.html", "dist/index.html");
console.log("AEGIS X production build completed.");
