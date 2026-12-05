/**
 * vs — the video studio CLI. Topic-independent: every command takes a project slug and reads
 * projects/<slug>/project.json. See README.md for the full workflow.
 */
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { qa, Spec } from "./lib/qa";
import { contactSheet, ROOT, stills, video } from "./lib/render";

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

/* ------------------------------------------------------------------ project helpers */
type Project = {
  slug: string;
  title: string;
  topic: string;
  brand: { name: string; tagline?: string; productDescription?: string; colors?: Record<string, string> };
  targetAudience?: string;
  objective?: string;
  tone?: string[];
  narration: { language: string; script: string; voice: string; voiceOverrides: Record<string, unknown>; pacing: { speedScale: number; gapScale: number } };
  video: { targetDuration_s: number; aspectRatio: string; resolution: [number, number]; fps: number; variants?: Record<string, unknown> };
  style: string;
  audio: { voiceOnly: boolean; music: boolean; sfx: boolean; ambience?: boolean; sfxCues?: string; mixLoudness?: { integrated_lufs: number; true_peak_dbtp: number }; endHold_s: number; leadIn_s: number };
  composition: { id: string; entry?: string };
  customAssets?: Record<string, string>;
  outputs: { preview: string; final: string };
};
const projPath = (slug: string) => path.join(ROOT, "projects", slug, "project.json");
const load = (slug: string): Project => {
  const p = projPath(slug);
  if (!fs.existsSync(p)) throw new Error(`no project '${slug}' (expected ${path.relative(ROOT, p)}). Create one with: vs new <slug> --topic "…"`);
  return JSON.parse(fs.readFileSync(p, "utf8"));
};
const save = (p: Project) => fs.writeFileSync(projPath(p.slug), JSON.stringify(p, null, 2) + "\n");
const readJson = (rel: string) => JSON.parse(fs.readFileSync(path.join(ROOT, rel), "utf8"));
const timelineOf = (slug: string) => {
  const p = path.join(ROOT, "projects", slug, "timeline.json");
  return fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : null;
};
const PY = fs.existsSync(path.join(ROOT, ".venv/bin/python")) ? path.join(ROOT, ".venv/bin/python") : "python3";
function py(script: string, args: string[]) {
  const r = spawnSync(PY, [path.join(ROOT, script), ...args], { stdio: "inherit", cwd: ROOT });
  if (r.status !== 0) throw new Error(`${script} failed (${r.status})`);
}
const slugify = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 40);

/** The composition and props to render for a project: its bespoke composition, or the animatic. */
function target(p: Project, forceAnimatic = false): { comp: string; props: Record<string, unknown> } {
  if (!forceAnimatic && p.composition?.id && p.composition.id !== "Animatic") return { comp: p.composition.id, props: {} };
  const scenes = fs.existsSync(path.join(ROOT, "projects", p.slug, "scenes.json")) ? readJson(`projects/${p.slug}/scenes.json`).scenes : [];
  return { comp: "Animatic", props: { timeline: timelineOf(p.slug), scenes, audio: `audio/${p.slug}/voiceover.wav`, palette: { primary: p.brand.colors?.primary, soft: p.brand.colors?.soft } } };
}

/* ------------------------------------------------------------------ commands */
const HELP = `vs — reusable video production engine

  vs new <slug> --topic "…" [--brand Name] [--product "…"] [--audience "…"] [--objective "…"]
         [--language en-US] [--voice voices/cinematic-baritone.json] [--duration 60] [--aspect 16:9]
         [--fps 30] [--style styles/reference-style.json] [--tone "calm,premium"]
  vs import-reference <video> [--name ref-name]        analyse a reference and draft styles/<name>.json
  vs style <slug> <styles/x.json>                     select the style profile for a project
  vs storyboard <slug>                                storyboard/<slug>/STORYBOARD.md + keyframe sheet
  vs narration <slug> [--only id,id] [--qa]           generate / regenerate the voiceover
  vs mix <slug>                                       sound design: word-anchored SFX + ambience + voice → mastered mix
  vs voice <slug> <voices/x.json>                     change the voice and regenerate narration
  vs duration <slug> <seconds>                        retime narration pacing toward a target length
  vs preview <slug> [--animatic]                      540p preview render
  vs render <slug> [--animatic]                       final render + QA
  vs scene <slug> <S06> [--full] [--narration]        render one scene (and optionally re-voice it)
  vs stills <comp|slug> --frames a,b [--out dir] [--scale .5] [--cols 4]
  vs qa <slug> [--file path]                          technical QA + sampled frames for inspection
  vs export <slug> --format landscape|portrait        delivery variants (portrait only after landscape QA passes;
                                                      renders the <slug>-reel project when it exists)
`;

export async function run(argv: string[]) {
  const a = parse(argv);
  const [cmd] = a._;
  switch (cmd) {
    case "new": {
      const slug = slugify(a._[1] ?? String(a.brand ?? a.topic ?? "project"));
      if (fs.existsSync(projPath(slug))) throw new Error(`project ${slug} exists`);
      const dir = path.join(ROOT, "projects", slug);
      fs.mkdirSync(dir, { recursive: true });
      const [w, h] = String(a.aspect ?? "16:9") === "9:16" ? [1080, 1920] : String(a.aspect) === "1:1" ? [1080, 1080] : [1920, 1080];
      const brand = String(a.brand ?? slug.replace(/(^|-)(\w)/g, (_m, _s, c: string) => c.toUpperCase()));
      const p: Project = {
        slug,
        title: `${brand}`,
        topic: String(a.topic ?? ""),
        brand: { name: brand, tagline: String(a.tagline ?? ""), productDescription: String(a.product ?? ""), colors: {} },
        targetAudience: String(a.audience ?? ""),
        objective: String(a.objective ?? ""),
        tone: String(a.tone ?? "confident,calm,premium").split(","),
        narration: { language: String(a.language ?? "en-US"), script: `projects/${slug}/script.json`, voice: String(a.voice ?? "voices/cinematic-baritone.json"), voiceOverrides: {}, pacing: { speedScale: 1, gapScale: 1 } },
        video: { targetDuration_s: Number(a.duration ?? 60), aspectRatio: String(a.aspect ?? "16:9"), resolution: [w, h], fps: Number(a.fps ?? 30) },
        style: String(a.style ?? "styles/reference-style.json"),
        audio: { voiceOnly: true, music: false, sfx: false, endHold_s: 2.5, leadIn_s: 0.6 },
        composition: { id: "Animatic" },
        customAssets: {},
        outputs: { preview: `previews/${slug}/${brand}_Preview_540p.mp4`, final: `output/${brand}_Final.mp4` },
      };
      save(p);
      fs.writeFileSync(
        path.join(dir, "script.json"),
        JSON.stringify(
          { project: slug, notes: "One segment per spoken line. 'scene' groups lines; 'delivery' picks a performance preset from the voice profile; optional 'say' gives a pronunciation-only spelling.", segments: [{ id: "s01_open", scene: "S01", delivery: "opening", text: "Write the first line here.", gap_after_s: 0.8 }] },
          null,
          2,
        ) + "\n",
      );
      fs.writeFileSync(path.join(dir, "scenes.json"), JSON.stringify({ project: slug, concept: "", scenes: [{ id: "S01", title: "Opening", world: "night", intent: "", visual: "", camera: "", transition: "", assets: [], keyframes: [] }] }, null, 2) + "\n");
      fs.writeFileSync(
        path.join(dir, "CREATIVE_BRIEF.md"),
        `# ${brand} — creative brief\n\nTopic: ${p.topic}\n\n## Anti-template checklist (answer before any scene is built)\n\n- What is the single idea this film dramatises? (Nexus: *subtraction* — scattered light resolving into one source.)\n- Which visual metaphor is native to **this** product and could not be reused for another?\n- What does the reference teach (style profile), and what must be **different** from every previous project?\n- Which 2–3 moments carry the film? Build those first as style frames.\n- What will the audience literally see the product do? (No abstract "AI" particles.)\n\nThe engine provides motion, typography, camera, lighting, transitions, charts, product kit, 3D, audio sync and QA. Scenes are always directed per project: the animatic (\`vs preview ${slug} --animatic\`) is a timing tool, never the final film.\n`,
      );
      console.log(`created projects/${slug}/ (project.json, script.json, scenes.json, CREATIVE_BRIEF.md)\nnext: write the script, then  vs narration ${slug} --qa  →  vs storyboard ${slug}  →  vs preview ${slug} --animatic`);
      return;
    }
    case "import-reference": {
      const src = path.resolve(String(a._[1]));
      const name = slugify(String(a.name ?? path.basename(src, path.extname(src))));
      const dir = path.join(ROOT, "references", name);
      fs.mkdirSync(dir, { recursive: true });
      const copy = path.join(dir, "reference" + path.extname(src));
      if (!fs.existsSync(copy)) {
        fs.copyFileSync(src, copy);
        fs.chmodSync(copy, 0o444); // the reference is never modified
      }
      py("engine/analysis/analyze_reference.py", [copy, "--out", path.join(dir, "analysis"), "--style", path.join(ROOT, "styles", `${name}.json`), "--name", name]);
      console.log(`reference imported → references/${name}/ ; draft style → styles/${name}.json (complete the needs_review fields)`);
      return;
    }
    case "style": {
      const p = load(a._[1]);
      const s = String(a._[2]);
      if (!fs.existsSync(path.join(ROOT, s))) throw new Error(`no style ${s}`);
      p.style = s;
      save(p);
      console.log(`${p.slug}: style → ${s}`);
      return;
    }
    case "narration": {
      const p = load(a._[1]);
      const args = ["--project", path.relative(ROOT, projPath(p.slug))];
      if (a.only) args.push("--only", String(a.only));
      if (a.qa) args.push("--qa");
      py("engine/voice/generate_voiceover.py", args);
      return;
    }
    case "voice": {
      const p = load(a._[1]);
      const v = String(a._[2]);
      if (!fs.existsSync(path.join(ROOT, v))) throw new Error(`no voice profile ${v}`);
      p.narration.voice = v;
      save(p);
      py("engine/voice/generate_voiceover.py", ["--project", path.relative(ROOT, projPath(p.slug)), "--qa"]);
      return;
    }
    case "duration": {
      const p = load(a._[1]);
      const T = Number(a._[2]);
      for (let pass = 0; pass < 3; pass++) {
        const tl = timelineOf(p.slug);
        if (!tl) throw new Error("generate narration first");
        const script = readJson(p.narration.script);
        const gaps = script.segments.reduce((s: number, x: { gap_after_s?: number }) => s + (x.gap_after_s ?? 0.5), 0) * p.narration.pacing.gapScale;
        const fixed = p.audio.leadIn_s + p.audio.endHold_s;
        const speech = tl.duration_s - gaps - fixed;
        if (Math.abs(tl.duration_s - T) < 0.6) break;
        let gapScale = (T - speech - fixed) / (gaps / p.narration.pacing.gapScale);
        gapScale = Math.max(0.55, Math.min(1.8, gapScale));
        const newGaps = (gaps / p.narration.pacing.gapScale) * gapScale;
        let speedScale = p.narration.pacing.speedScale;
        const remaining = T - newGaps - fixed;
        if (Math.abs(remaining - speech) > 0.5) speedScale = Math.max(0.85, Math.min(1.15, speedScale * (speech / remaining)));
        p.narration.pacing = { speedScale: Number(speedScale.toFixed(3)), gapScale: Number(gapScale.toFixed(3)) };
        p.video.targetDuration_s = T;
        save(p);
        console.log(`pass ${pass + 1}: ${tl.duration_s.toFixed(2)} s → target ${T} s  (gapScale ${p.narration.pacing.gapScale}, speedScale ${p.narration.pacing.speedScale})`);
        py("engine/voice/generate_voiceover.py", ["--project", path.relative(ROOT, projPath(p.slug))]);
      }
      console.log(`duration now ${timelineOf(p.slug).duration_s.toFixed(2)} s — scenes re-time automatically from the timeline`);
      return;
    }
    case "storyboard": {
      const p = load(a._[1]);
      const tl = timelineOf(p.slug);
      if (!tl) throw new Error("generate narration first (vs narration <slug>)");
      const sc = readJson(`projects/${p.slug}/scenes.json`);
      const fps = tl.fps;
      const segBy = (id: string) => tl.segments.find((s: { id: string }) => s.id === id);
      const wordFrame = (key: string) => {
        const [sid, w] = key.split(":");
        const s = segBy(sid);
        const ww = s?.words.find((x: { w: string }) => x.w.toLowerCase().replace(/[^a-z']/g, "") === w);
        return ww ? ww.frame + 6 : s ? Math.round((s.startFrame + s.endFrame) / 2) : 0;
      };
      const out = path.join(ROOT, "storyboard", p.slug);
      const frames: number[] = sc.scenes.flatMap((s: { keyframes?: string[] }) => (s.keyframes ?? []).map(wordFrame));
      const t = target(p, !!a.animatic);
      let sheet = "";
      if (frames.length) {
        const files = await stills(t.comp, frames, path.join(out, "keyframes"), { scale: 0.5, props: { ...t.props, mute: true }, prefix: "kf" });
        sheet = path.join(out, "keyframes.jpg");
        contactSheet(files, sheet, 4);
      }
      const fmt = (f: number) => `${(f / fps).toFixed(2)} s (f${f})`;
      let md = `# ${p.title} — storyboard\n\nGenerated by \`vs storyboard ${p.slug}\` from projects/${p.slug}/scenes.json and the measured voiceover timeline (${tl.duration_s.toFixed(2)} s, ${tl.durationInFrames} frames @ ${fps} fps). Re-run after any narration change: all timings below come from the audio.\n\n**Concept.** ${sc.concept}\n\n`;
      md += `![keyframes](keyframes.jpg)\n\n| Scene | Narration | Start | End | Intent |\n|---|---|---|---|---|\n`;
      for (const s of sc.scenes) {
        const segs = tl.segments.filter((x: { scene: string }) => x.scene === s.id);
        if (!segs.length) continue;
        md += `| ${s.id} ${s.title} | ${segs.map((x: { text: string }) => x.text).join(" ")} | ${fmt(segs[0].startFrame)} | ${fmt(segs[segs.length - 1].endFrame)} | ${s.intent ?? ""} |\n`;
      }
      for (const s of sc.scenes) {
        const segs = tl.segments.filter((x: { scene: string }) => x.scene === s.id);
        md += `\n## ${s.id} — ${s.title}\n\n`;
        md += `- **World:** ${s.world ?? "night"}\n- **Intent:** ${s.intent ?? ""}\n- **Visual:** ${s.visual ?? ""}\n- **Camera:** ${s.camera ?? ""}\n- **Transition out:** ${s.transition ?? ""}\n- **Assets:** ${(s.assets ?? []).join(", ")}\n`;
        md += `- **Sync points:**\n`;
        for (const g of segs) md += `  - "${g.text}" — ${g.words.map((w: { w: string; frame: number }) => `${w.w}@${w.frame}`).join(" ")}\n`;
      }
      fs.mkdirSync(out, { recursive: true });
      fs.writeFileSync(path.join(out, "STORYBOARD.md"), md);
      console.log(`storyboard → ${path.relative(ROOT, path.join(out, "STORYBOARD.md"))}${sheet ? ` (+ ${path.relative(ROOT, sheet)})` : ""}`);
      return;
    }
    case "preview":
    case "render": {
      const p = load(a._[1]);
      const t = target(p, !!a.animatic);
      const preview = cmd === "preview";
      const out = path.join(ROOT, preview ? p.outputs.preview : p.outputs.final);
      console.log(`${cmd} ${p.slug} (${t.comp}) → ${path.relative(ROOT, out)}`);
      if (p.audio.sfxCues && !a.animatic) await run(["mix", p.slug]);
      await video(t.comp, out, { scale: preview ? 0.5 : 1, crf: preview ? 22 : 16, props: t.props, concurrency: Number(a.concurrency ?? 4) });
      if (!preview) await run(["qa", p.slug]);
      return;
    }
    case "scene": {
      const p = load(a._[1]);
      const id = String(a._[2]);
      const tl = timelineOf(p.slug);
      if (a.narration) {
        const ids = tl.segments.filter((s: { scene: string }) => s.scene === id).map((s: { id: string }) => s.id).join(",");
        py("engine/voice/generate_voiceover.py", ["--project", path.relative(ROOT, projPath(p.slug)), "--only", ids, "--qa"]);
      }
      const t2 = timelineOf(p.slug);
      const segs = t2.segments.filter((s: { scene: string }) => s.scene === id);
      if (!segs.length) throw new Error(`no narration for scene ${id}`);
      const from = Math.max(0, segs[0].startFrame - 20);
      const to = Math.min(t2.durationInFrames - 1, segs[segs.length - 1].endFrame + 30);
      const out = path.join(ROOT, "previews", p.slug, "scenes", `${id}.mp4`);
      const t = target(p, !!a.animatic);
      await video(t.comp, out, { scale: a.full ? 1 : 0.5, crf: 20, props: t.props, frameRange: [from, to] });
      console.log(`scene ${id} (f${from}–${to}) → ${path.relative(ROOT, out)}`);
      return;
    }
    case "stills": {
      const id = a._[1] ?? "Nexus";
      let comp = id;
      let props: Record<string, unknown> = { mute: true };
      if (fs.existsSync(projPath(id))) {
        const t = target(load(id), !!a.animatic);
        comp = t.comp;
        props = { ...t.props, mute: true };
      }
      const frames = String(a.frames).split(",").map(Number);
      const out = path.resolve(ROOT, String(a.out ?? `previews/stills/${id}`));
      const files = await stills(comp, frames, out, { scale: Number(a.scale ?? 0.5), props });
      contactSheet(files, path.join(out, "sheet.png"), Number(a.cols ?? 4));
      console.log(`sheet → ${path.relative(ROOT, path.join(out, "sheet.png"))}`);
      return;
    }
    case "mix": {
      const p = load(a._[1]);
      if (!p.audio.sfxCues) throw new Error(`${p.slug} has no audio.sfxCues (voice-only project)`);
      py("engine/audio/mix.py", ["--project", p.slug]);
      return;
    }
    case "qa": {
      const p = load(a._[1]);
      const file = path.resolve(ROOT, String(a.file ?? p.outputs.final));
      const preview = file.includes("Preview");
      const [w, h] = p.video.resolution;
      const tl = timelineOf(p.slug);
      const d = tl?.duration_s ?? p.video.targetDuration_s;
      const spec: Spec = { width: preview ? w / 2 : w, height: preview ? h / 2 : h, fps: p.video.fps, minDuration: d - 0.2, maxDuration: d + 0.2, lufs: p.audio.mixLoudness?.integrated_lufs ?? -16, truePeak: p.audio.mixLoudness?.true_peak_dbtp ?? -1 };
      const outDir = path.join(ROOT, "previews", p.slug, preview ? "qa-preview" : "qa-final");
      const r = qa(file, spec, outDir, Number(a.every ?? 2));
      for (const c of r.checks) console.log(`${c.ok ? "PASS" : "FAIL"}  ${c.name.padEnd(22)} ${c.value}   (expected ${c.expected})`);
      console.log(`frames for inspection: ${r.sheets.map((s) => path.relative(ROOT, s)).join(", ")}`);
      if (r.checks.some((c) => !c.ok)) process.exitCode = 1;
      return;
    }
    case "export": {
      const p = load(a._[1]);
      const format = String(a.format ?? "landscape");
      if (format === "landscape") {
        await run(["render", p.slug]);
        return;
      }
      const qaFile = path.join(ROOT, "previews", p.slug, "qa-final", "qa.json");
      const ok = fs.existsSync(qaFile) && JSON.parse(fs.readFileSync(qaFile, "utf8")).checks.every((c: { ok: boolean }) => c.ok);
      if (!ok) throw new Error("portrait export is blocked until the landscape master has passed QA (vs render <slug>)");
      // a 9:16 cut is its own project (own read, timing, layouts, mix), e.g. nexus → nexus-reel
      if (fs.existsSync(projPath(`${p.slug}-reel`))) {
        await run(["render", `${p.slug}-reel`]);
        return;
      }
      const comp = `${p.composition.id}Portrait`;
      const rootSrc = fs.readFileSync(path.join(ROOT, "src/Root.tsx"), "utf8");
      if (!rootSrc.includes(`id="${comp}"`))
        throw new Error(
          `no '${comp}' composition registered. Portrait is a re-composed edit (9:16 layouts per scene), not a crop of the landscape master; build src/projects/${p.slug}/…Portrait and register it in src/Root.tsx first.`,
        );
      const out = path.join(ROOT, p.outputs.final.replace(/\.mp4$/, "_Portrait.mp4"));
      await video(comp, out, { scale: 1, crf: 16 });
      console.log(`portrait → ${path.relative(ROOT, out)}`);
      return;
    }
    default:
      console.log(HELP);
  }
}
