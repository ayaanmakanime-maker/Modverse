"""Per-run reports (JSON + Markdown compliance report) and the local review dashboard."""
from __future__ import annotations

import html
import json
from pathlib import Path

from .util import read_json, ts

REMINDERS = [
    "Upload manually to Instagram as a Reel from your own account. No collab posts, no added logos.",
    "Submit the Reel link on Content Rewards within 30 minutes of posting (start the timer below when you post).",
    "Check Instagram Insights after it gets views: at least 50% of the audience must be in the USA, UK, Canada, Australia or New Zealand.",
    "Payouts only start at 5,000 eligible views, after the campaign approves the clip. Nothing here guarantees approval or views.",
    "Never boost with bots, engagement pods, or follow/like-for-like. One strike removes you from all Reach campaigns.",
    "Don't post near-identical clips, and use the clip's own frame as the cover (thumbnails/ folder).",
]


def _plain(o):
    """NumPy scalars (np.bool_, np.float32 ...) from the analysis steps, as plain JSON values."""
    if hasattr(o, "item"):
        return o.item()
    raise TypeError(f"Object of type {type(o).__name__} is not JSON serializable")


def write_run_report(root: Path, run: dict) -> Path:
    vid = run["video_id"]
    jpath = root / "reports" / f"{vid}.json"
    jpath.write_text(json.dumps(run, indent=2, ensure_ascii=False, default=_plain))
    md = [f"# Compliance report: {run['source']['title']}", "",
          f"- Source URL: {run['source']['url']}",
          f"- Channel check: **{'AUTHORIZED' if run['validation']['authorized'] else 'NOT AUTHORIZED'}** "
          f"({'; '.join(run['validation']['evidence'])})",
          f"- Processed: {run['processed_at']}",
          f"- Campaign rules checked: {run['rules_source']}",
          f"- Software-assisted steps used: {', '.join(k for k, v in run['assisted_features'].items() if v is True)}",
          f"- Organizer written confirmation of software-assisted editing: "
          f"{'yes' if run['organizer_confirmed_ai_assist'] else 'NOT CONFIRMED (you chose to proceed; the campaign bans AI-generated content, and this pipeline generates none)'}",
          *([f"- Acquisition: {run['acquisition']['mode']}; downloaded {run['acquisition'].get('downloaded_mb', 0):.0f} MB"
              + (f" instead of ~{run['acquisition']['full_quality_size_mb']:.0f} MB for the whole video at full quality"
                 if run['acquisition'].get('full_quality_size_mb') else "")
              + (f" (source file {run['acquisition']['source_file_mb']:.0f} MB)"
                 if run['acquisition'].get('source_file_mb') else "")
              + (f"; temporary files {run['acquisition']['temp']}" if run['acquisition'].get('temp') else "")]
            if run.get("acquisition") else []),
          *(["- Campaign AI rule(s) on the page: " + " | ".join(run["campaign_ai_rules"])] if run.get("campaign_ai_rules") else []),
          f"- Source length {run['stats'].get('source_minutes', '?')} min -> target up to {run['stats'].get('target_clips', '?')} clips",
          f"- Candidates scored: {run['stats']['candidates']}; clips exported: {len(run['clips'])}; "
          f"skipped: {len(run['skipped'])}", "",
          "## Clips", ""]
    for c in run["clips"]:
        md += [f"### {c['filename']}  ({c['qc']['status']})",
               f"- Original timestamps: {ts(c['source_start'])} - {ts(c['source_end'])} "
               f"(clip length {c['duration']:.1f}s)",
               f"- Topic: {c['topic']} | Highlight score: {c['score']}/100 "
               f"(hook {c['parts']['hook']}, retention {c['parts']['retention']}, entertainment {c['parts']['entertainment']}, "
               f"clarity {c['parts']['clarity']}, shareability {c['parts']['shareability']})",
               f"- Why: {', '.join(c['reasons']) or 'overall score'}",
               f"- Hashtags: {' '.join(c['hashtags'])}", "",
               "Caption:", "", "```", c["caption"], "```", "",
               "QC:"] + [f"- [{'x' if k['ok'] else ' '}] {k['check']}: {k['detail']}" for k in c["qc"]["checks"]] + \
              ["", "Human review:"] + [f"- {r}" for r in c["qc"]["human_review"]] + [""]
    if run["skipped"]:
        md += ["## Skipped candidates", ""] + [f"- {ts(s['s'])}-{ts(s['e'])}: {s['reason']}" for s in run["skipped"]] + [""]
    md += ["## Before you post", ""] + [f"- {r}" for r in REMINDERS] + [
        "", "_Scores are heuristic estimates of clip quality, not predictions. No clip is guaranteed views or approval._"]
    mpath = root / "reports" / f"{vid}_compliance.md"
    mpath.write_text("\n".join(md))
    return mpath


def build_dashboard(root: Path) -> Path:
    runs = []
    for p in sorted((root / "reports").glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            r = read_json(p)
            if "clips" in r:
                runs.append(r)
        except Exception:
            continue
    data = json.dumps(runs, ensure_ascii=False).replace("</", "<\\/")
    reminders = "".join(f"<li>{html.escape(r)}</li>" for r in REMINDERS)
    page = TEMPLATE.replace("__DATA__", data).replace("__REMINDERS__", reminders)
    out = root / "dashboard.html"
    out.write_text(page)
    return out


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TJR Vault - clip review</title>
<style>
:root{--bg:#0f1113;--card:#181b1f;--line:#2a2f35;--text:#e9ecef;--muted:#9aa3ad;--ok:#7bc67e;--warn:#e8c34a;--bad:#e5735c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
header{padding:24px 32px;border-bottom:1px solid var(--line)}h1{margin:0;font-size:22px}header p{margin:4px 0 0;color:var(--muted)}
.wrap{padding:24px 32px;max-width:1400px;margin:auto}.rem{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 20px;margin-bottom:24px}
.rem h2{font-size:15px;margin:0 0 6px}.rem li{color:var(--muted);margin:2px 0}
.run h2{font-size:18px;margin:28px 0 4px}.run .meta{color:var(--muted);font-size:13px;margin-bottom:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(620px,1fr));gap:18px}
.clip{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;display:grid;grid-template-columns:240px 1fr;gap:16px}
video{width:240px;aspect-ratio:9/16;border-radius:8px;background:#000}
.top{display:flex;justify-content:space-between;align-items:baseline;gap:8px}.name{font-weight:600;word-break:break-all}
.pill{font-size:12px;padding:2px 8px;border-radius:99px;white-space:nowrap}.ready{background:#1f3322;color:var(--ok)}.attn{background:#3a3218;color:var(--warn)}
.kv{color:var(--muted);font-size:13px;margin:6px 0}.kv b{color:var(--text);font-weight:500}
.bars{display:grid;grid-template-columns:110px 1fr 30px;gap:2px 8px;font-size:12px;color:var(--muted);margin:8px 0}
.bar{height:6px;background:var(--line);border-radius:3px;margin-top:6px}.bar i{display:block;height:100%;background:var(--muted);border-radius:3px}
textarea{width:100%;min-height:150px;background:#111417;color:var(--text);border:1px solid var(--line);border-radius:8px;padding:8px;font-family:inherit;font-size:13px;line-height:1.45;resize:vertical}
button{background:#2b3138;color:var(--text);border:1px solid var(--line);border-radius:7px;padding:6px 12px;cursor:pointer;font-size:13px}button:hover{background:#353c44}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:8px}.timer{font-variant-numeric:tabular-nums;font-size:13px;color:var(--muted)}
.timer.late{color:var(--bad)}details{margin-top:8px;font-size:13px}summary{cursor:pointer;color:var(--muted)}
details li{margin:2px 0}.ok{color:var(--ok)}.no{color:var(--warn)}a{color:#8ab4f8}
@media(max-width:700px){.grid{grid-template-columns:1fr}.clip{grid-template-columns:1fr}video{width:100%}}
</style></head><body>
<header><h1>TJR Vault: clip review</h1><p>Watch, check, copy the caption, post manually, then submit within 30 minutes.</p></header>
<div class="wrap">
<div class="rem"><h2>Before and after posting</h2><ul>__REMINDERS__</ul></div>
<div id="runs"></div>
</div>
<script>
const RUNS = __DATA__;
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt = t => { t = Math.max(0, t); const h = Math.floor(t/3600), m = Math.floor(t%3600/60), s = (t%60).toFixed(1).padStart(4,"0"); return (h? h+":"+String(m).padStart(2,"0") : m)+":"+s; };
function srcLink(url, t){ try{ const u = new URL(url); if(/youtu/.test(u.host)){ u.searchParams.set("t", Math.floor(t)+"s"); return u.toString(); } }catch(e){} return url; }
async function copy(id, btn){ const el = document.getElementById(id); try{ await navigator.clipboard.writeText(el.value); }catch(e){ el.select(); document.execCommand("copy"); } btn.textContent = "Copied"; setTimeout(()=>btn.textContent="Copy caption", 1500); }
function tick(){ document.querySelectorAll("[data-timer]").forEach(el => { const k = el.dataset.timer, t0 = +localStorage.getItem("posted:"+k); if(!t0){ el.textContent = "Not posted yet"; el.classList.remove("late"); return; }
  const left = 30*60 - (Date.now()-t0)/1000; if(left > 0){ el.textContent = "Submit within " + Math.floor(left/60) + ":" + String(Math.floor(left%60)).padStart(2,"0"); el.classList.remove("late"); } else { el.textContent = "30-minute window passed"; el.classList.add("late"); } }); }
function posted(k){ localStorage.setItem("posted:"+k, Date.now()); tick(); }
function reset(k){ localStorage.removeItem("posted:"+k); tick(); }
const root = document.getElementById("runs");
if(!RUNS.length) root.innerHTML = "<p>No clips yet. Run <code>./clip.sh URL</code>.</p>";
RUNS.forEach(run => {
  const sec = document.createElement("section"); sec.className = "run";
  sec.innerHTML = `<h2>${esc(run.source.title)}</h2><div class="meta"><a href="${esc(run.source.url)}" target="_blank" rel="noopener">${esc(run.source.url)}</a> &middot; ${run.validation.authorized ? "authorized source" : "NOT an authorized source"} &middot; processed ${esc(run.processed_at)} &middot; ${run.clips.length} clips &middot; <a href="reports/${esc(run.video_id)}_compliance.md">compliance report</a></div><div class="grid"></div>`;
  const grid = sec.querySelector(".grid");
  run.clips.forEach((c, i) => {
    const id = run.video_id + "_" + i, ready = c.qc.status.startsWith("READY");
    const bars = Object.entries(c.parts).map(([k,v]) => `<span>${k}</span><div class="bar"><i style="width:${v}%"></i></div><span>${v}</span>`).join("");
    const checks = c.qc.checks.map(k => `<li class="${k.ok?"ok":"no"}">${k.ok?"&#10003;":"&#9888;"} ${esc(k.check)}: <span style="color:var(--muted)">${esc(k.detail)}</span></li>`).join("");
    const review = c.qc.human_review.map(r => `<li>${esc(r)}</li>`).join("");
    const div = document.createElement("div"); div.className = "clip";
    div.innerHTML = `<video controls preload="metadata" playsinline poster="thumbnails/${esc(c.thumbnail)}" src="finished_clips/${esc(c.filename)}"></video>
    <div><div class="top"><span class="name">${esc(c.filename)}</span><span class="pill ${ready?"ready":"attn"}">${esc(c.qc.status)}</span></div>
    <div class="kv">Source: <b><a href="${esc(srcLink(run.source.url, c.source_start))}" target="_blank" rel="noopener">${fmt(c.source_start)} - ${fmt(c.source_end)}</a></b> &middot; Length <b>${c.duration.toFixed(1)}s</b> &middot; Topic <b>${esc(c.topic)}</b> &middot; Score <b>${c.score}</b>/100</div>
    <div class="bars">${bars}</div>
    <textarea id="cap_${id}" readonly>${esc(c.caption)}</textarea>
    <div class="row"><button onclick="copy('cap_${id}', this)">Copy caption</button><button onclick="posted('${id}')">I just posted it</button><button onclick="reset('${id}')">Reset</button><span class="timer" data-timer="${id}"></span></div>
    <details ${ready?"":"open"}><summary>Quality checks</summary><ul>${checks}</ul></details>
    <details><summary>Human review needed</summary><ul>${review}</ul></details>
    <details><summary>Transcript</summary><p style="color:var(--muted)">${esc(c.text)}</p></details></div>`;
    grid.appendChild(div);
  });
  root.appendChild(sec);
});
tick(); setInterval(tick, 1000);
</script></body></html>
"""
