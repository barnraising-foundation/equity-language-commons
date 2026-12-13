import { readdirSync, statSync } from "node:fs";
import { join, relative, sep } from "node:path";

// One page per template plus every top-level page. These run in all nine browser projects.
export const representative = [
  "/",
  "/about/",
  "/accessibility/",
  "/chapters/",
  "/chapters/race-ethnicity/",
  "/contribute/",
  "/glossary/",
  "/methodology/",
  "/privacy/",
  "/search/",
  "/sources/",
  "/sources/sierra-club/",
  "/terms/latinx/",
  "/terms-of-use/",
  "/404.html",
];

// Every built page, read from dist/ at run time (the web server builds it first).
export function builtPages(
  dist = join(import.meta.dirname, "../../dist"),
): string[] {
  const pages: string[] = [];
  const walk = (dir: string) => {
    for (const name of readdirSync(dir)) {
      const path = join(dir, name);
      if (statSync(path).isDirectory()) walk(path);
      else if (name === "index.html") {
        const route = relative(dist, dir).split(sep).join("/");
        pages.push(route ? `/${route}/` : "/");
      }
    }
  };
  walk(dist);
  return pages.sort();
}
