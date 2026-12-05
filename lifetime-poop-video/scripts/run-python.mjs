// Run a Python script inside the project's virtualenv, creating it (numpy + scipy) if needed.
//   node scripts/run-python.mjs audio/build_audio.py
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";

const ROOT = path.resolve(import.meta.dirname, "..");
const win = process.platform === "win32";
const VENV = path.join(ROOT, ".venv");
const PY = path.join(VENV, win ? "Scripts/python.exe" : "bin/python");

const run = (cmd, args) => {
  const r = spawnSync(cmd, args, { stdio: "inherit", cwd: ROOT });
  if (r.status !== 0) throw new Error(`${cmd} ${args.join(" ")} failed (${r.status})`);
};

if (!fs.existsSync(PY)) {
  const sys = process.env.PYTHON ?? (win ? "python" : "python3");
  console.log(`creating virtualenv with ${sys}…`);
  run(sys, ["-m", "venv", VENV]);
}
const probe = spawnSync(PY, ["-c", "import numpy, scipy"], { cwd: ROOT });
if (probe.status !== 0) run(PY, ["-m", "pip", "install", "--quiet", "numpy", "scipy"]);

const [script, ...rest] = process.argv.slice(2);
if (!script) throw new Error("usage: node scripts/run-python.mjs <script.py> [args]");
run(PY, [path.join(ROOT, script), ...rest]);
