// Checks, before a deployment, that the engine Worker stays within the limits of Cloudflare.
//
//   cd workers/engine && npm ci && uv sync && uv run pywrangler sync   (after scripts/bundle_engine.py)
//   node scripts/engine_size.mjs
//
// Memory: Cloudflare runs the top level of src/entry.py at deployment and stores the memory it left
// behind. This script runs the same file in the same Python (Pyodide) and reads the size of that memory.
// It only ever grows, so a peak at start-up counts even if everything is freed again. 113.1 MB has been
// deployed; 135.8 MB was refused ("Invalid typed array length", code 10021).
// Upload: the files of the Worker, uncompressed, may add up to 64 MiB.
// Files: Cloudflare reads at most 10,000 headers of an upload, two for every file. 4,966 files have been
// deployed; 5,012 were refused ("multipart: message too large", code 10021).

import { appendFileSync, existsSync, readdirSync, statSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const MEMORY_MB = { warn: 95, fail: 113.2 };
const UPLOAD_MIB = { warn: 52, fail: 64 };
const FILES = { warn: 2500, fail: 4500 };

const engine = resolve(process.argv[2] ?? join(dirname(fileURLToPath(import.meta.url)), "../workers/engine"));
const src = join(engine, "src");
const vendored = join(engine, "python_modules");
for (const needed of [join(src, "calculation_index.py"), vendored]) {
  if (!existsSync(needed)) {
    console.error(`${needed} is missing: run scripts/bundle_engine.py and "uv run pywrangler sync" first.`);
    process.exit(2);
  }
}

const files = [src, vendored].flatMap((root) =>
  readdirSync(root, { recursive: true })
    .filter((name) => !name.includes("__pycache__"))
    .map((name) => statSync(join(root, name)))
    .filter((stat) => stat.isFile()),
);
const uploadMib = files.reduce((sum, stat) => sum + stat.size, 0) / 2 ** 20;

// Node would print the whole minified line of Pyodide with an error raised inside it.
process.on("uncaughtException", (error) => {
  console.error(error.message);
  process.exit(2);
});

// Pyodide is a development dependency of workers/engine.
const pyodide = createRequire(join(engine, "package.json")).resolve("pyodide/pyodide.mjs");
const { loadPyodide } = await import(pathToFileURL(pyodide).href);
const python = await loadPyodide();
python.mountNodeFS("/src", src);
python.mountNodeFS("/python_modules", vendored);
const calculations = python.runPython(`
import sys, types

sys.dont_write_bytecode = True
sys.path[:0] = ["/src", "/python_modules"]
runtime = types.ModuleType("workers")  # provided by Cloudflare
runtime.Response = runtime.WorkerEntrypoint = object
sys.modules["workers"] = runtime
import entry

entry.api.ping()["calculations"]
`);
const memoryMb = python._module.HEAPU8.length / 1e6;

const results = [
  ["Memory at start-up", memoryMb.toFixed(1), "MB", MEMORY_MB],
  ["Upload", uploadMib.toFixed(1), "MiB", UPLOAD_MIB],
  ["Number of files", files.length, "files", FILES],
];
const lines = [`Engine Worker with ${calculations} calculations in ${files.length} files`, ""];
lines.push("| | now | warning above | refused above |", "| --- | --- | --- | --- |");
for (const [what, value, unit, limit] of results) {
  lines.push(`| ${what} | ${value} ${unit} | ${limit.warn} ${unit} | ${limit.fail} ${unit} |`);
  const text = `${what} of the engine Worker is ${value} ${unit}`;
  if (value > limit.fail) {
    console.log(`::error::${text}; the limit is ${limit.fail} ${unit}. See docs/deploy.md.`);
    process.exitCode = 1;
  } else if (value > limit.warn) {
    console.log(`::warning::${text}, close to the limit of ${limit.fail} ${unit}. See docs/deploy.md.`);
  }
}
console.log(lines.join("\n"));
if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, `${lines.join("\n")}\n\n`);
