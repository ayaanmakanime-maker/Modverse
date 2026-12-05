import path from "node:path";
import { contactSheet, ROOT, stills } from "./lib/render";

type Args = { _: string[]; [k: string]: string | boolean | string[] };
function parse(argv: string[]): Args {
  const a: Args = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const s = argv[i];
    if (s.startsWith("--")) {
      const [k, v] = s.slice(2).split("=");
      if (v !== undefined) a[k] = v;
      else if (argv[i + 1] && !argv[i + 1].startsWith("--")) a[k] = argv[++i];
      else a[k] = true;
    } else a._.push(s);
  }
  return a;
}

export async function run(argv: string[]) {
  const a = parse(argv);
  const [cmd] = a._;
  switch (cmd) {
    case "stills": {
      // vs stills <compId> --frames 10,20,30 [--out dir] [--scale 0.5] [--cols 4]
      const comp = a._[1] ?? "Nexus";
      const frames = String(a.frames).split(",").map(Number);
      const out = path.resolve(ROOT, String(a.out ?? `previews/stills/${comp}`));
      const files = await stills(comp, frames, out, { scale: Number(a.scale ?? 0.5), props: { mute: true } });
      contactSheet(files, path.join(out, "sheet.png"), Number(a.cols ?? 4));
      console.log(`sheet → ${path.relative(ROOT, path.join(out, "sheet.png"))}`);
      return;
    }
    default:
      console.log("usage: vs <command> …  (run `vs help`)");
  }
}
