// Copies the marketing website (../site) into public/, so one Next.js server serves the website at /
// and the desk at /desk, locally and on Vercel. Runs before `npm run dev` and `npm run build`.
// The copies are git-ignored; edit the website in ../site, never in public/.
import { cpSync, existsSync, readdirSync } from "node:fs";
import { join } from "node:path";

const SRC = join(import.meta.dirname, "..", "..", "site");
const DEST = join(import.meta.dirname, "..", "public");
const SKIP = new Set(["tools"]); // the page builder is not part of the site

if (!existsSync(SRC)) {
  console.log("sync-site: ../site not found; serving the copy already in public/");
} else {
  let n = 0;
  for (const name of readdirSync(SRC)) {
    if (SKIP.has(name)) continue;
    cpSync(join(SRC, name), join(DEST, name), { recursive: true, force: true });
    n++;
  }
  console.log(`sync-site: copied ${n} website items into public/`);
}
