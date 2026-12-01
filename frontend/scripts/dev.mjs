import { context } from "esbuild";
import { copyFile, mkdir } from "node:fs/promises";
import { buildOptions } from "./esbuild.config.mjs";

await mkdir("dist", { recursive: true });
await copyFile("index.html", "dist/index.html");

const ctx = await context(buildOptions);
await ctx.watch();

const server = await ctx.serve({
  host: "127.0.0.1",
  port: 5173,
  servedir: "dist"
});

console.log(`AEGIS X Frontend: http://127.0.0.1:5173`);

process.on("SIGINT", async () => {
  await ctx.dispose();
  process.exit(0);
});
