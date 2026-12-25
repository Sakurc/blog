// Cross-platform stand-in for the previous `cp -r dist/pagefind public/`
// build step: cmd.exe, the shell npm/pnpm runs scripts with on Windows,
// has no `cp`, so the full build used to fail there. Keeping the index in
// public/ lets `astro dev` and subsequent builds serve it.
import { cpSync, readdirSync, readFileSync, rmSync } from "node:fs";
import { join } from "node:path";

const uiFiles = [
  "pagefind-ui.js",
  "pagefind-ui.css",
  "pagefind-modular-ui.js",
  "pagefind-modular-ui.css",
];
const uiPaths = new Set(uiFiles.map(file => join("dist", "pagefind", file)));

// Keep all generated UI files if another built asset mentions any of them.
function referencesGeneratedUi(directory) {
  return readdirSync(directory, { withFileTypes: true }).some(entry => {
    const path = join(directory, entry.name);
    if (entry.isDirectory()) return referencesGeneratedUi(path);
    if (!entry.isFile() || uiPaths.has(path)) return false;
    if (!/\.(?:html|css|[cm]?js|json)$/.test(entry.name)) return false;
    const content = readFileSync(path, "utf8");
    return uiFiles.some(file => content.includes(file));
  });
}

if (!referencesGeneratedUi("dist")) {
  for (const directory of ["dist/pagefind", "public/pagefind"]) {
    for (const file of uiFiles) {
      rmSync(join(directory, file), { force: true });
    }
  }
}

cpSync("dist/pagefind", "public/pagefind", { recursive: true, force: true });
