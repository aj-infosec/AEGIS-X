export const buildOptions = {
  entryPoints: ["src/main.tsx"],
  bundle: true,
  outdir: "dist/assets",
  entryNames: "main",
  assetNames: "media/[name]-[hash]",
  publicPath: "/assets",
  format: "esm",
  target: "es2022",
  jsx: "automatic",
  sourcemap: true,
  loader: {
    ".png": "file",
    ".svg": "file",
    ".jpg": "file",
    ".jpeg": "file",
    ".webp": "file"
  }
};
