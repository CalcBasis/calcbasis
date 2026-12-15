#!/usr/bin/env node
// Checks that every LaTeX string in catalog.json renders in KaTeX (the website renders them with it).
//
//   cd workers/gateway && node ../../scripts/check_katex.mjs [path/to/catalog.json]
//
// KaTeX is a devDependency of workers/gateway; it is resolved from the current directory.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";

const katex = createRequire(resolve(process.cwd(), "package.json"))("katex");
const path = process.argv[2] ?? resolve(process.cwd(), "../../catalog.json");
const catalog = JSON.parse(readFileSync(path, "utf8"));

const failures = [];
let checked = 0;
function check(where, latex) {
  checked += 1;
  if (typeof latex !== "string" || latex.trim() === "") {
    failures.push(`${where}: empty`);
    return;
  }
  try {
    katex.renderToString(latex, { throwOnError: true, strict: "error", displayMode: true });
  } catch (error) {
    failures.push(`${where}: ${error.message}`);
  }
}
function symbols(where, items) {
  for (const item of items ?? []) {
    if ("symbol" in item) check(`${where} symbol ${item.symbol}`, item.symbol_latex);
    symbols(`${where} ${item.name}`, item.row_fields);
  }
}

if (catalog.schema_version < 2) {
  console.error(`catalog schema_version is ${catalog.schema_version}; expected 2 or later`);
  process.exit(1);
}
for (const entry of catalog.calculations) {
  (entry.formulas ?? []).forEach((formula, i) => check(`${entry.id} formula ${i + 1}`, formula.latex));
  for (const key of ["inputs", "outputs", "intermediates"]) symbols(`${entry.id} ${key}`, entry[key]);
}
for (const failure of failures) console.error(`KATEX  ${failure}`);
console.log(`${checked} LaTeX strings checked, ${failures.length} failed.`);
process.exit(failures.length ? 1 : 0);
