#!/usr/bin/env -S npx tsx
/** vs — the video studio CLI (see README). Commands are added in cli/commands.ts. */
import { run } from "./commands";
run(process.argv.slice(2)).catch((e) => {
  console.error(e instanceof Error ? e.message : e);
  process.exit(1);
});
