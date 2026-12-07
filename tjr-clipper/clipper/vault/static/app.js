"use strict";
// TJR Vault dashboard. Plain JS, no external requests. Every number shown comes from the local API;
// empty states say so instead of inventing data.
const $ = (s, el = document) => el.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const fmt = n => n == null ? "–" : Number(n).toLocaleString("en-US");
const usd = n => n == null ? "–" : "$" + Number(n).toLocaleString("en-US", {minimumFractionDigits: 2, maximumFractionDigits: 2});
const ts = t => { t = Math.max(0, t || 0); const h = Math.floor(t / 3600), m = Math.floor(t % 3600 / 60), s = Math.floor(t % 60);
  return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(s).padStart(2, "0"); };
const LABEL = {funny: "Funny", financial_drama: "Financial drama", psychology: "Psychology", lifestyle_motivation: "Lifestyle & motivation", education: "Education"};
let TAB = "overview", INR = null;

async function api(path, body) {
  const r = await fetch(path, body ? {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)} : {});
  const j = await r.json().catch(() => ({error: "bad response"}));
  if (!r.ok) throw new Error(j.error || r.statusText);
  return j;
}
function toast(msg, bad) { const t = $("#toast"); t.textContent = msg; t.style.borderColor = bad ? "var(--bad)" : "var(--line)";
  t.classList.add("on"); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("on"), 3800); }
async function act(path, body, okMsg) { try { await api(path, body); if (okMsg) toast(okMsg); render(); } catch (e) { toast(e.message, true); } }

document.querySelectorAll("#tabs button").forEach(b => b.onclick = () => {
  document.querySelectorAll("#tabs button").forEach(x => x.classList.toggle("on", x === b)); TAB = b.dataset.tab; render(); });

async function header() {
  try { const o = await api("/api/overview");
    const mode = {DRY_RUN: ["Dry run", "warn"], MANUAL_APPROVAL: ["Manual approval", "ok"], AUTOMATIC: ["Automatic", "ok"]}[o.mode];
    $("#status").innerHTML = `<span class="pill ${mode[1]}">${mode[0]}</span>` +
      (o.stopped ? `<span class="pill bad">Emergency stop</span>` : o.paused ? `<span class="pill warn">Paused</span>` : "") +
      `<span class="pill">${o.queue.days_left} day${o.queue.days_left === 1 ? "" : "s"} of clips</span>`;
  } catch (e) { $("#status").innerHTML = `<span class="pill bad">${esc(e.message)}</span>`; }
}

// ----------------------------------------------------------------- charts (SVG, hover tooltips, table view)
function barChart(rows, {label, value, unit = "", fmtv = fmt, note = ""}) {
  if (!rows.length) return `<div class="empty">No data yet.</div>`;
  const W = 520, rowH = 30, left = 150, right = 70, H = rows.length * rowH + 8;
  const max = Math.max(...rows.map(r => r[value] || 0)) || 1;
  const bars = rows.map((r, i) => { const w = Math.max(2, (W - left - right) * (r[value] || 0) / max), y = i * rowH + 6, h = 18;
    return `<g class="hit" data-tip="${esc(r[label])}: ${esc(fmtv(r[value]))}${unit}${r.n != null ? " · " + r.n + " post" + (r.n === 1 ? "" : "s") : ""}">
      <rect x="0" y="${y - 4}" width="${W}" height="${rowH}" fill="transparent"/>
      <text x="${left - 10}" y="${y + 13}" text-anchor="end" fill="var(--ink2)" font-size="12">${esc(String(r[label]).slice(0, 22))}</text>
      <path d="M${left},${y} h${w - 4} a4,4 0 0 1 4,4 v${h - 8} a4,4 0 0 1 -4,4 h${-(w - 4)} z" fill="var(--s1)"/>
      <text x="${left + w + 6}" y="${y + 13}" fill="var(--ink)" font-size="12">${esc(fmtv(r[value]))}${unit}</text></g>`; }).join("");
  const table = `<details><summary>Table</summary><table><tr><th>${esc(label)}</th><th class="num">${esc(value)}</th><th class="num">posts</th></tr>` +
    rows.map(r => `<tr><td>${esc(r[label])}</td><td class="num">${esc(fmtv(r[value]))}${unit}</td><td class="num">${r.n ?? ""}</td></tr>`).join("") + `</table></details>`;
  return `<div class="chart"><svg viewBox="0 0 ${W} ${H}" role="img"><line x1="${left}" x2="${left}" y1="0" y2="${H}" stroke="var(--axis)"/>${bars}</svg><div class="tip"></div></div>` +
    (note ? `<div class="small muted">${esc(note)}</div>` : "") + table;
}
function lineChart(series) {
  const names = Object.keys(series).filter(k => series[k].length);
  if (!names.length) return `<div class="empty">No published posts with analytics yet.</div>`;
  const color = {youtube: "var(--s1)", instagram: "var(--s2)"}, nice = {youtube: "YouTube", instagram: "Instagram"};
  const dates = [...new Set(names.flatMap(n => series[n].map(p => p.date)))].sort();
  const max = Math.max(...names.flatMap(n => series[n].map(p => p.views))) || 1;
  const W = 640, H = 220, L = 52, R = 80, T = 10, B = 26;
  const x = d => L + (dates.length < 2 ? (W - L - R) / 2 : (W - L - R) * dates.indexOf(d) / (dates.length - 1));
  const y = v => T + (H - T - B) * (1 - v / max);
  const ticks = [0, .5, 1].map(f => Math.round(max * f));
  let g = ticks.map(t => `<line x1="${L}" x2="${W - R}" y1="${y(t)}" y2="${y(t)}" stroke="var(--line)"/><text x="${L - 8}" y="${y(t) + 4}" text-anchor="end" font-size="11" fill="var(--ink2)">${fmt(t)}</text>`).join("");
  g += `<text x="${L}" y="${H - 6}" font-size="11" fill="var(--ink2)">${esc(dates[0])}</text><text x="${W - R}" y="${H - 6}" text-anchor="end" font-size="11" fill="var(--ink2)">${esc(dates[dates.length - 1])}</text>`;
  names.forEach(n => { const pts = series[n]; const d = pts.map((p, i) => (i ? "L" : "M") + x(p.date) + "," + y(p.views)).join(" ");
    const last = pts[pts.length - 1];
    g += `<path d="${d}" fill="none" stroke="${color[n]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>` +
      pts.map(p => `<circle cx="${x(p.date)}" cy="${y(p.views)}" r="4" fill="${color[n]}" stroke="var(--surface)" stroke-width="2"/>`).join("") +
      `<text x="${x(last.date) + 8}" y="${y(last.views) + 4}" font-size="12" fill="var(--ink)">${nice[n]}</text>`; });
  const hits = dates.map(d => { const tip = esc(d) + " · " + names.map(n => nice[n] + " " + fmt((series[n].find(p => p.date === d) || {}).views)).join(" · ");
    return `<g class="hit" data-tip="${tip}"><rect x="${x(d) - 14}" y="${T}" width="28" height="${H - T - B}" fill="transparent"/></g>`; }).join("");
  const legend = `<div class="legend">${names.map(n => `<span><i style="background:${color[n]}"></i>${nice[n]}</span>`).join("")}</div>`;
  const table = `<details><summary>Table</summary><table><tr><th>Date</th>${names.map(n => `<th class="num">${nice[n]}</th>`).join("")}</tr>` +
    dates.map(d => `<tr><td>${d}</td>${names.map(n => `<td class="num">${fmt((series[n].find(p => p.date === d) || {}).views)}</td>`).join("")}</tr>`).join("") + "</table></details>";
  return legend + `<div class="chart"><svg viewBox="0 0 ${W} ${H}" role="img">${g}${hits}</svg><div class="tip"></div></div>` + table;
}
function wireTips() {
  document.querySelectorAll(".chart").forEach(ch => { const tip = $(".tip", ch);
    ch.querySelectorAll(".hit").forEach(h => { h.onmousemove = e => { const r = ch.getBoundingClientRect();
      tip.textContent = h.dataset.tip; tip.style.left = Math.min(r.width - 160, e.clientX - r.left + 12) + "px"; tip.style.top = (e.clientY - r.top - 34) + "px"; tip.style.opacity = 1; };
      h.onmouseleave = () => tip.style.opacity = 0; }); });
}

// ----------------------------------------------------------------- views
const V = {};
V.overview = async () => {
  const o = await api("/api/overview");
  const blocked = Object.entries(o.blocked).filter(([, w]) => w.length);
  return `<div class="grid g4">
    <div class="card tile"><div class="k">Uploads today (IST)</div><div class="v">${o.uploads_today}</div><div class="s">${o.mode === "DRY_RUN" ? "simulated (dry run)" : "published"}</div></div>
    <div class="card tile"><div class="k">Approved clips ready</div><div class="v">${o.queue.approved_or_scheduled}</div><div class="s">${o.queue.pending_review} awaiting your review</div></div>
    <div class="card tile"><div class="k">Days of content left</div><div class="v">${o.queue.days_left}</div><div class="s">target ${o.queue.target} clips (7 days)</div></div>
    <div class="card tile"><div class="k">Total views (latest)</div><div class="v">${fmt(o.total_views)}</div><div class="s">from platform analytics</div></div>
    <div class="card tile"><div class="k">Estimated earnings</div><div class="v">${usd(o.estimated_usd)}</div><div class="s">upper bound, not confirmed</div></div>
    <div class="card tile"><div class="k">Confirmed earnings</div><div class="v">${usd(o.confirmed_usd)}</div><div class="s">${usd(o.received_usd)} received</div></div></div>
  ${o.mode !== "DRY_RUN" && blocked.length ? `<div class="card" style="margin-top:16px"><h2>Live publishing is blocked</h2>${blocked.map(([who, w]) => `<div class="alert">${esc(who)}: ${esc(w.join("; "))}</div>`).join("")}</div>` : ""}
  ${o.mode === "DRY_RUN" ? `<div class="alert" style="margin-top:16px">Dry run: every upload and submission is simulated. Switch modes in System once accounts are connected and tested.</div>` : ""}
  <div class="card" style="margin-top:16px"><h2>Upcoming uploads</h2>${o.upcoming.length ? `<table><tr><th>When</th><th>Platform</th><th>Clip</th><th>State</th></tr>` +
    o.upcoming.map(u => `<tr><td>${esc(u.when)}</td><td>${esc(u.platform)}</td><td>${esc(u.headline || u.clip_id)}</td><td>${esc(u.state)}${u.error ? `<div class="small muted">${esc(u.error)}</div>` : ""}</td></tr>`).join("") + "</table>" : `<div class="empty">Nothing scheduled. Approve clips in the Clip library.</div>`}</div>`;
};
const pct = v => v == null ? "–" : Math.round(v * 100) + "%";
const bar = v => v == null ? "" : `<div class="meter"><i style="width:${Math.round(Math.min(1, v) * 100)}%"></i></div>`;
const states = o => Object.entries(o || {}).map(([k, n]) => `${n} ${k.replace("_", " ")}`).join(" · ") || "none";
V.campaigns = async () => {
  const r = await api("/api/campaigns");
  if (r.error) return `<div class="alert bad">Campaign config error: ${esc(r.error)}</div>`;
  if (!r.campaigns.length) return `<div class="empty">No campaigns. Copy campaigns/_example.json to campaigns/&lt;id&gt;.json.</div>`;
  return `<p class="small muted">Campaigns come from campaigns/*.json (add a creator or campaign there, no code). Ordered by priority: open to creators in India, worldwide audiences, low minimums, then how your posts actually performed. A campaign whose permission or eligibility can't be confirmed is never processed or published.</p>` +
    `<div class="grid">` + r.campaigns.map(c => { const e = c.eligibility, p = c.payout, a = c.audience, ear = c.earnings || {}, b = c.budget || {};
    return `<div class="card"><div class="row" style="justify-content:space-between"><h2 style="margin:0">${esc(c.name)} <span class="muted small">(${esc(c.id)})</span></h2>
      <span class="row"><span class="pill ${e.process ? "ok" : "bad"}">${e.process ? "Eligible" : "Blocked"}</span><span class="pill">priority ${c.priority}</span>
      <span class="pill ${c.content_rewards_confirmed ? "ok" : "warn"}">Content Rewards ${c.content_rewards_confirmed ? "joined" : "not confirmed"}</span></span></div>
      ${e.reasons.map(x => `<div class="alert bad">${esc(x)}</div>`).join("")}${e.warnings.map(x => `<div class="alert">${esc(x)}</div>`).join("")}
      <div class="grid g3" style="margin-top:10px">
        <div><h3>Creator &amp; permission</h3><div>${esc(c.creator.name)} <span class="muted">${esc(c.credit || "")}</span></div>
          <div class="small muted">Permission: ${c.permission.confirmed ? "confirmed" : "NOT confirmed"} · “${esc((c.permission.evidence || "").slice(0, 180))}”</div>
          <div class="small muted">Creator countries: ${esc((c.creator_eligibility.countries || []).join(", "))} (${c.creator_eligibility.confirmed ? "confirmed" : "unconfirmed"})</div>
          ${c.rules_url ? `<div class="small"><a href="${esc(c.rules_url)}" target="_blank" rel="noopener">rules page</a>${c.submit_url ? ` · <a href="${esc(c.submit_url)}" target="_blank" rel="noopener">submit page</a>` : ""}</div>` : ""}</div>
        <div><h3>Terms (campaign file)</h3><table>
          <tr><td>Rate</td><td class="num">${p.rate_per_1k_usd != null ? "$" + p.rate_per_1k_usd + " / 1K" : "–"}</td></tr>
          <tr><td>Min views</td><td class="num">${fmt(p.min_views)}</td></tr><tr><td>Min / max payout</td><td class="num">${usd(p.min_payout_usd)} / ${usd(p.max_payout_usd)}</td></tr>
          <tr><td>Audience</td><td class="num">${a.worldwide ? "worldwide" : esc((a.eligible_countries || []).join(", ") || "–")}${a.min_share ? " (≥" + Math.round(a.min_share * 100) + "%)" : ""}</td></tr>
          <tr><td>Length</td><td class="num">${c.duration.min}–${c.duration.max} s</td></tr>
          <tr><td>Hashtags</td><td class="num">${esc(c.required_hashtags.join(" "))}</td></tr>
          <tr><td>Watermark</td><td class="num">${esc(c.watermark || "none")}</td></tr>
          <tr><td>Expires</td><td class="num">${esc(c.expires || "not set")}</td></tr></table></div>
        <div><h3>Progress</h3><table>
          <tr><td>Clips</td><td class="num">${esc(states(c.clips))}</td></tr>
          <tr><td>Discovered items</td><td class="num">${esc(states(c.items))}</td></tr>
          <tr><td>Submissions</td><td class="num">${esc(states(ear.submissions))}</td></tr>
          <tr><td>Views (latest)</td><td class="num">${fmt(ear.views)}</td></tr>
          <tr><td>Estimated / confirmed</td><td class="num">${usd(ear.estimated_usd)} / ${usd(ear.confirmed_usd)}</td></tr>
          <tr><td>Min payout reached (confirmed)</td><td class="num">${pct((ear.min_payout || {}).progress_confirmed)}${bar((ear.min_payout || {}).progress_confirmed)}</td></tr>
          <tr><td>Budget left</td><td class="num">${b.remaining_usd != null ? usd(b.remaining_usd) : "unknown"} of ${usd(b.total_usd)}</td></tr>
          <tr><td>Posting accounts</td><td class="num">${esc(c.accounts.join(", ") || "none: add one in campaigns/accounts.json")}</td></tr></table></div></div>
      <details><summary>Sources (${c.sources.length})</summary><table>${c.sources.map(s => `<tr><td>${esc(s.platform)}</td><td>${esc(s.label)}</td><td>${s.enabled ? "on" : "off"}</td><td class="small muted">${esc(s.pipeline === "daily" ? "./daily.sh" : s.media || "")}</td></tr>`).join("")}</table></details></div>`; }).join("") + `</div>`;
};
V.creators = async () => {
  const [cr, pl] = await Promise.all([api("/api/creators"), api("/api/platforms")]);
  const creds = Object.entries(pl.credentials || {});
  return `<div class="grid g2"><div class="card"><h2>Creators</h2>${cr.length ? `<table><tr><th>Creator</th><th>Campaigns</th><th>Platforms</th><th class="num">Clips</th><th class="num">Published</th></tr>` +
      cr.map(c => `<tr><td>${esc(c.name)} <span class="muted small">${esc(c.credit || "")}</span></td><td>${c.campaigns.map(x => `${esc(x.id)} <span class="pill ${x.eligible ? "ok" : "bad"}">${x.eligible ? "eligible" : "blocked"}</span>`).join(" ")}</td>
        <td>${esc(c.platforms.join(", "))}</td><td class="num">${c.clips}</td><td class="num">${c.published}</td></tr>`).join("") + "</table>" : `<div class="empty">No creators configured.</div>`}</div>
    <div class="card"><h2>Source platforms</h2><table><tr><th>Platform</th><th>Discovery</th><th>Items</th></tr>${pl.sources.map(s => `<tr><td>${esc(s.platform)}</td>
      <td>${s.discovery_ready ? `<span class="pill ok">ready</span>` : `<span class="pill warn">needs ${esc(s.needs.join(", ").replace("|", " or "))}</span>`}</td><td class="small">${esc(states(s.items))}</td></tr>`).join("")}</table>
      <div class="small muted" style="margin-top:6px">API usage today: YouTube ${fmt(pl.quota_today.youtube)} units · Twitch ${fmt(pl.quota_today.twitch)} requests${pl.last_discover ? " · last discovery " + esc(pl.last_discover.at) : ""}</div></div>
    <div class="card"><h2>Credentials (environment, values never shown)</h2>${pl.credentials_error ? `<div class="alert bad">${esc(pl.credentials_error)}</div>` : ""}<table>${creds.map(([k, v]) => `<tr><td><code>${esc(k)}</code></td><td>${esc(v.what)}</td><td>${v.set ? `<span class="pill ok">set</span>` : `<span class="pill">not set</span>`}</td></tr>`).join("")}</table>
      <div class="small muted">Set them in ~/.tjr-vault/env (chmod 600). See docs/MULTI_PLATFORM.md.</div></div>
    <div class="card"><h2>Publishing accounts</h2><table>${pl.publishing.map(a => `<tr><td>${esc(a.platform)}</td><td>${esc(a.key)}</td><td>${a.connected ? "connected" : "not connected"}</td><td>${a.tested ? "tested" : "not tested"}</td><td>${a.enabled ? "" : "disabled"}</td></tr>`).join("")}</table>
      ${(pl.last_discover && pl.last_discover.blockers || []).map(x => `<div class="alert">${esc(x.campaign)} ${esc(x.source)}: ${esc(x.needs)}</div>`).join("")}</div></div>`;
};
let ITEM_FILTER = "";
V.discovery = async () => {
  const list = await api("/api/items" + (ITEM_FILTER ? "?status=" + ITEM_FILTER : ""));
  const f = [["", "all"], ["queued", "queued"], ["needs_media", "needs media"], ["processing", "processing"], ["done", "done"], ["failed", "failed"], ["discovered", "discovery only"], ["skipped", "skipped"]]
    .map(([k, l]) => `<button class="btn ${ITEM_FILTER === k ? "on" : ""}" data-if="${k}">${l}</button>`).join("");
  return `<p class="small muted">What <code>./hub.sh discover</code> found on each campaign's sources. Only items with authorised media are processed (<code>./hub.sh process</code>); the rest say what is missing. Kick VODs stay with ./daily.sh.</p>
    <div class="filters">${f}</div>${list.length ? `<div class="card"><table><tr><th>Published</th><th>Campaign</th><th>Platform</th><th>Title</th><th class="num">Length</th><th class="num">Views</th><th>Status</th><th></th></tr>` +
    list.map(i => `<tr><td class="small">${esc((i.published_at || "").slice(0, 10))}</td><td>${esc(i.campaign_id)}</td><td>${esc(i.platform)} <span class="muted small">${esc(i.kind)}</span></td>
      <td>${i.url && /^https?:/.test(i.url) ? `<a href="${esc(i.url)}" target="_blank" rel="noopener">${esc(i.title)}</a>` : esc(i.title)}${i.hints ? ` <span class="pill">${i.hints} viewer hints</span>` : ""}</td>
      <td class="num">${i.duration ? ts(i.duration) : "–"}</td><td class="num">${fmt(i.views)}</td>
      <td>${esc(i.status.replace("_", " "))}${i.clips != null ? ` · ${i.clips} clip(s)` : ""}${i.note ? `<div class="small muted">${esc(i.note)}</div>` : ""}${i.last_error ? `<div class="small ev-warn">${esc(i.last_error)}</div>` : ""}</td>
      <td>${["failed", "skipped", "needs_media", "done"].includes(i.status) ? `<button class="btn small" data-item="${esc(i.uid)}" data-ia="retry">Queue</button>` : ""}
        ${["queued", "failed", "needs_media", "discovered"].includes(i.status) ? `<button class="btn small" data-item="${esc(i.uid)}" data-ia="skip">Skip</button>` : ""}</td></tr>`).join("") + "</table></div>"
    : `<div class="empty">Nothing discovered${ITEM_FILTER ? " in this state" : " yet: run ./hub.sh discover"}.</div>`}`;
};
V.sources = async () => {
  const s = await api("/api/sources");
  return `<div class="card"><div class="row" style="justify-content:space-between"><h2>kick.com/${esc(s.channel)}: ended streams</h2>
    <div class="row"><span class="small muted">Last production run: ${esc(s.last_production || "never from the dashboard")}</span><button class="btn pri" id="produce">Top up queue now</button></div></div>
    <p class="small muted">New streams are found automatically on every production run (up to ${s.max_new_per_run} new streams transcribed per run). Casino and betting-app streams are skipped. Manual URLs still work with ./clip.sh.</p>
    ${s.recordings.length ? `<table><tr><th>Date</th><th>Title</th><th class="num">Length</th><th>Category</th><th>Processed</th><th class="num">Clips used</th></tr>` +
    s.recordings.map(r => `<tr><td>${esc(r.date)}</td><td><a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.title)}</a></td><td class="num">${r.minutes} min</td><td>${esc(r.category || "–")}</td><td>${esc(r.transcribed_at || "no")}</td><td class="num">${r.clips_used}</td></tr>`).join("") + "</table>" : `<div class="empty">No streams processed yet.</div>`}
    ${s.errors.length ? `<h3 style="margin-top:14px">Recent acquisition messages</h3>` + s.errors.map(e => `<div class="alert">${esc(e.at)}: ${esc(e.message)}</div>`).join("") : ""}</div>`;
};
let CLIP_FILTER = "pending_review";
V.clips = async () => {
  const list = await api("/api/clips" + (CLIP_FILTER === "all" ? "" : "?status=" + CLIP_FILTER));
  const f = ["pending_review", "approved", "scheduled", "published", "rejected", "all"].map(k =>
    `<button class="btn ${CLIP_FILTER === k ? "on" : ""}" data-f="${k}">${k.replace("_", " ")}</button>`).join("");
  const cards = list.map(c => {
    const rub = c.rubric ? Object.entries(c.rubric).map(([k, v]) => { const max = {hook: 30, retention: 25, entertainment: 20, appeal: 15, payoff: 10}[k];
      return `<span>${k}</span><i style="width:${100 * v / max}%"></i><span>${v}/${max}</span>`; }).join("") : "";
    const hooks = (c.hooks || []).map(h => `<li><span>${esc(h.text)} <span class="muted small">(${esc(h.source)})</span></span><span class="row"><span class="muted small">${h.score}</span>
      <button class="btn small" data-hook="${esc(h.text)}" data-id="${c.id}" data-suffix="${esc(c.title_suffix || " #TJR #shorts")}">Use as title</button></span></li>`).join("");
    return `<div class="card clip" id="c_${c.id}">
      <div>${c.video ? `<video controls preload="none" playsinline ${c.thumb ? `poster="/media/${encodeURI(c.thumb)}"` : ""} src="/media/${encodeURI(c.video)}"></video>` : `<div class="empty">file missing</div>`}</div>
      <div><div class="row" style="justify-content:space-between"><strong>${esc(c.headline || "(no headline)")}</strong>
        <span class="row">${c.campaign_id && c.campaign_id !== "tjr" ? `<span class="pill">${esc(c.campaign_id)}</span>` : ""}<span class="pill">${esc(LABEL[c.category] || c.category)}</span><span class="pill ${c.score >= 75 ? "ok" : "warn"}">score ${c.score}</span>
        <span class="pill ${String(c.qc_status).startsWith("READY") ? "ok" : "warn"}">${esc(c.qc_status)}</span><span class="pill">${esc(c.status)}</span></span></div>
        <div class="small muted">${esc(c.source_title)} (${esc(c.source_date)}) · ${ts(c.source_start)}–${ts(c.source_end)} · ${Number(c.duration).toFixed(1)} s · style ${esc(c.style || "–")}</div>
        ${(c.qc_flags || []).map(x => `<div class="alert">${esc(x)}</div>`).join("")}
        <div class="scorebar">${rub}</div>
        <h3>Headline options (on-screen headline is burned into the video)</h3><ul class="hooks">${hooks || "<li class=muted>none</li>"}</ul>
        <label class="f">YouTube title</label><input type="text" data-k="yt_title" value="${esc(c.yt_title)}">
        <label class="f">YouTube description</label><textarea data-k="yt_description">${esc(c.yt_description)}</textarea>
        <label class="f">Instagram caption</label><textarea data-k="ig_caption">${esc(c.ig_caption)}</textarea>
        <div class="row" style="margin-top:10px"><button class="btn" data-save="${c.id}">Save text</button>
          ${c.status === "pending_review" || c.status === "rejected" ? `<button class="btn pri" data-a="approve" data-id="${c.id}">Approve</button>` : ""}
          ${["pending_review", "approved", "scheduled"].includes(c.status) ? `<button class="btn danger" data-a="reject" data-id="${c.id}">Reject</button>` : ""}
          ${(c.posts || []).map(p => p.url ? `<a href="${esc(p.url)}" target="_blank" rel="noopener" class="small">${esc(p.platform)} link</a>` : "").join(" ")}</div>
        <details><summary>Transcript</summary><p class="small muted">${esc(c.text)}</p></details></div></div>`; }).join("");
  return `<div class="filters">${f}</div><div class="grid">${cards || `<div class="empty">No clips here.</div>`}</div>`;
};
V.queue = async () => {
  const q = await api("/api/queue");
  if (!q.length) return `<div class="empty">The publishing queue is empty.</div>`;
  return `<div class="card"><h2>Publishing queue</h2><table><tr><th>Slot (IST)</th><th>Account</th><th>Clip</th><th>Upload</th><th>Link</th><th>Content Rewards</th><th></th></tr>` +
    q.map(p => `<tr><td>${esc(p.when)}</td><td>${esc(p.platform)}${p.account_key && p.account_key !== "default" ? ":" + esc(p.account_key) : ""}</td><td>${esc(p.headline || p.clip_id)}${p.campaign_id !== "tjr" ? ` <span class="pill">${esc(p.campaign_id)}</span>` : ""}</td>
      <td>${esc(p.state)}${p.error ? `<div class="small ev-warn">${esc(p.error)}</div>` : ""}</td>
      <td>${p.url && !p.url.startsWith("dry-run") ? `<a href="${esc(p.url)}" target="_blank" rel="noopener">open</a>` : esc(p.url || "")}</td>
      <td>${p.sub_id ? `${esc(p.sub_state)}${p.sub_state === "pending" ? ` · <span class="count" data-deadline="${esc(p.deadline_at)}"></span>` : ""}
        ${p.sub_state === "pending" ? `<div class="row"><button class="btn pri small" data-sub="${p.sub_id}" data-s="submitted">I submitted it</button><button class="btn small" data-copy="${esc(p.url)}">Copy link</button></div>` : ""}
        ${p.sub_state === "submitted" ? `<div class="row"><button class="btn small" data-sub="${p.sub_id}" data-s="approved">Approved</button><button class="btn small" data-sub="${p.sub_id}" data-s="rejected">Rejected</button></div>` : ""}
        ${["approved", "submitted"].includes(p.sub_state) ? `<div class="row small"><input type="number" placeholder="confirmed $" data-earn="${p.sub_id}" style="width:110px"><input type="number" placeholder="eligible views" data-ev="${p.sub_id}" style="width:120px"><button class="btn small" data-earnsave="${p.sub_id}">Save</button></div>` : ""}` : "–"}</td>
      <td>${["failed", "held"].includes(p.state) ? `<button class="btn small" data-post="${p.id}" data-pa="retry">Retry</button>` : ""}
        ${["scheduled", "held", "failed"].includes(p.state) ? `<button class="btn small danger" data-post="${p.id}" data-pa="cancel">Cancel</button>` : ""}</td></tr>`).join("") + "</table></div>";
};
V.accounts = async () => {
  const a = await api("/api/accounts");
  const acc = (name, x, cmd) => `<div class="card"><h2>${name}</h2>${x.bound ? `<div class="row">${x.bound.picture ? `<img src="${esc(x.bound.picture)}" width="44" height="44" style="border-radius:50%" alt="" referrerpolicy="no-referrer">` : ""}
    <div><strong>${esc(x.bound.name)}</strong> <span class="muted">${esc(x.bound.handle || "")}</span><div class="small muted">ID ${esc(x.bound.id)} · confirmed ${esc(x.bound.confirmed_at)}</div></div></div>
    <div class="alert ${x.tested ? "ok" : ""}">${x.tested ? "Integration test passed " + esc(x.tested.at) : "Integration test not passed yet: run " + esc(cmd.replace("connect", "test").split(" --")[0])}</div>
    <div class="small muted">Token in Keychain: ${x.token_stored ? "yes" : "no"}${x.token_expires ? " · expires " + new Date(x.token_expires * 1000).toLocaleDateString() + " (auto-refreshed)" : ""}</div>`
    : `<div class="empty">Not connected. In Terminal: <code>${esc(cmd)}</code></div>`}</div>`;
  const cr = a.content_rewards;
  const t = (a.campaign || {}).terms || {};
  return `<div class="grid g2">${acc("YouTube channel", a.youtube, "./vault.sh connect youtube --client-secret ~/Downloads/client_secret.json")}
    ${acc("Instagram account", a.instagram, "./vault.sh connect instagram")}
    <div class="card"><h2>Content Rewards</h2>${cr ? `<div>Campaign <code>${esc(cr.campaign_id)}</code>, joined: ${cr.joined ? "yes" : "no"}</div>
      <div class="small muted">Instagram there: ${esc(cr.instagram)} · YouTube there: ${esc(cr.youtube)} · status seen: ${esc(cr.status_seen)} · confirmed ${esc(cr.confirmed_at)}</div>
      <div class="alert">Submissions are assisted (Content Rewards has no public clipper API): you get an alert with the link copied and the campaign page open.</div>`
      : `<div class="empty">Not confirmed. In Terminal: <code>./vault.sh connect contentrewards</code></div>`}</div>
    <div class="card"><h2>Campaign rules (live check)</h2><table>
      <tr><td>Rate</td><td class="num">${t.rate_per_1k_usd != null ? "$" + t.rate_per_1k_usd + " / 1K views" : "–"}</td></tr>
      <tr><td>Minimum views</td><td class="num">${fmt(t.min_views)}</td></tr><tr><td>Max per video</td><td class="num">${usd(t.max_payout_usd)}</td></tr>
      <tr><td>Submit within</td><td class="num">${t.submit_within_minutes ? t.submit_within_minutes + " min" : "–"}</td></tr>
      <tr><td>Platforms</td><td class="num">${esc((t.platforms || []).join(", ") || "–")}</td></tr>
      <tr><td>Campaign closed?</td><td class="num">${t.closed ? "page says closed" : "no sign"}</td></tr>
      <tr><td>Organizer OK'd AI-assisted editing</td><td class="num">${a.organizer_confirmed_ai_assist ? "yes" : "not confirmed"}</td></tr></table>
      <div class="small muted">Checked ${a.campaign && a.campaign.checked ? new Date(a.campaign.checked * 1000).toLocaleString() : "not yet"}</div></div></div>
    <div class="card" style="margin-top:16px"><h2>All publishing accounts (campaigns/accounts.json)</h2>${(a.registry || []).some(r => r.error) ? `<div class="alert bad">${esc(a.registry[0].error)}</div>` :
      `<table><tr><th>Account</th><th>Connected as</th><th>Campaigns</th><th class="num">Today / cap</th><th>Status</th><th>Next posts</th></tr>` + (a.registry || []).map(r => `<tr>
        <td>${esc(r.platform)} · <strong>${esc(r.key)}</strong>${r.enabled ? "" : ` <span class="pill">disabled</span>`}${r.expected_id ? `<div class="small muted">pinned to ${esc(r.expected_id)}</div>` : ""}</td>
        <td>${r.bound ? `${esc(r.bound.name)} <span class="muted small">${esc(r.bound.handle || "")} · ${esc(r.bound.id)}</span>` : `<span class="muted">not connected: <code>./vault.sh connect ${esc(r.platform)}${r.key === "default" ? "" : " --account " + esc(r.key)}</code></span>`}</td>
        <td>${Object.entries(r.content_rewards || {}).map(([c, ok]) => `${esc(c)} <span class="pill ${ok ? "ok" : "warn"}">${ok ? "CR joined" : "CR not confirmed"}</span>`).join(" ")}</td>
        <td class="num">${r.today} / ${r.cap} <span class="muted small">(${r.per_day[0]}–${r.per_day[1]})</span></td>
        <td>${r.tested ? `<span class="pill ok">tested</span>` : `<span class="pill">test pending</span>`} ${r.token_stored ? "" : `<span class="pill">no token</span>`}</td>
        <td class="small">${r.planned.slice(0, 3).map(p => `${esc(p.when)} · ${esc(p.state)}`).join("<br>") || "–"}</td></tr>`).join("") + "</table>"}</div>
    ${a.slots && a.slots.next ? `<div class="card" style="margin-top:16px"><h2>Posting slots</h2><div class="small muted">${a.slots.mode === "audience" ? "US Eastern / UK local times, converted per date (daylight saving included), inside your IST submission windows " + esc(a.slots.windows.map(w => w.join("–")).join(", ")) : "Fixed IST slots"} · ${a.slots.per_day} per account per day</div>
      <div class="row" style="margin-top:8px">${a.slots.next.map(t => `<span class="pill">${esc(t)}</span>`).join("")}</div>
      ${a.slots.audience ? `<div class="small muted" style="margin-top:6px">${a.slots.audience.map(z => esc(z.zone) + ": " + esc(z.times.join(", "))).join(" · ")}</div>` : ""}</div>` : ""}`;
};
V.analytics = async () => {
  const a = await api("/api/analytics");
  if (!a.posts_measured) return `<div class="empty">No analytics yet. Numbers appear 24 hours after the first real (non-dry-run) post.</div>`;
  const avg = rows => barChart(rows, {label: "label", value: "avg_views", note: "Average views per post; small samples are noisy."});
  return `<div class="grid g2"><div class="card"><h2>Views over time</h2>${lineChart(a.over_time)}</div>
    <div class="card"><h2>By content category</h2>${avg(a.by_category)}</div><div class="card"><h2>By headline source</h2>${avg(a.by_hook)}</div>
    <div class="card"><h2>By editing style</h2>${avg(a.by_style)}</div><div class="card"><h2>By posting slot</h2>${avg(a.by_slot)}</div>
    <div class="card"><h2>By clip length</h2>${avg(a.by_length)}</div>
    <div class="card"><h2>Audience countries (share of views)</h2>${barChart(a.geo, {label: "country", value: "share", unit: "%", fmtv: v => v})}<div class="small muted">${esc(a.geo_note)}</div></div>
    <div class="card"><h2>Best clips</h2><table><tr><th>Clip</th><th>Platform</th><th class="num">Views</th><th class="num">Avg % viewed</th></tr>${a.best.map(b =>
      `<tr><td>${esc(b.headline)}</td><td>${esc(b.platform)}</td><td class="num">${fmt(b.views)}</td><td class="num">${b.avg_view_pct ?? "–"}</td></tr>`).join("")}</table></div></div>`;
};
V.revenue = async () => {
  const r = await api("/api/revenue");
  INR = r.inr_per_usd;
  const inr = v => INR && v != null ? ` <span class="small muted">≈ ₹${Math.round(v * INR).toLocaleString("en-IN")}</span>` : "";
  const s = r.submissions;
  return `<div class="grid g4">
    <div class="card tile"><div class="k">Estimated gross</div><div class="v">${usd(r.estimated_gross_usd)}${inr(r.estimated_gross_usd)}</div><div class="s">upper bound from views × rate</div></div>
    <div class="card tile"><div class="k">Estimated fees / net</div><div class="v">${r.estimated_fees_usd == null ? "–" : usd(r.estimated_fees_usd) + " / " + usd(r.estimated_net_usd)}</div><div class="s">${r.estimated_fees_usd == null ? "set vault.payout_fee_pct to estimate" : "from your fee setting"}</div></div>
    <div class="card tile"><div class="k">Confirmed (Content Rewards)</div><div class="v">${usd(r.confirmed_usd)}${inr(r.confirmed_usd)}</div><div class="s">entered by you</div></div>
    <div class="card tile"><div class="k">Received</div><div class="v">${usd(r.received_usd)}${inr(r.received_usd)}</div><div class="s">fees ${usd(r.received_fees_usd)}</div></div>
    <div class="card tile"><div class="k">Submissions</div><div class="v">${s.total || 0}</div><div class="s">${["pending", "submitted", "approved", "rejected", "missed"].map(k => (s[k] || 0) + " " + k).join(" · ")}</div></div></div>
    <div class="alert" style="margin-top:14px">${esc(r.note)} Terms used: ${r.terms.rate_per_1k_usd != null ? "$" + r.terms.rate_per_1k_usd + "/1K, min " + fmt(r.terms.min_views) + " views, max " + usd(r.terms.max_payout_usd) : "not verified yet"}${INR ? " · INR at " + INR + " per USD (" + esc(r.inr_rate_note || "indicative") + ")" : ""}. Withdrawals are never started from here.</div>
    <div class="card" style="margin-top:14px"><h2>By campaign</h2>${Object.keys(r.by_campaign || {}).length ? `<table><tr><th>Campaign</th><th class="num">Posts</th><th class="num">Views</th><th>Submissions</th><th class="num">Estimated</th><th class="num">Confirmed</th><th>Min payout</th><th class="num">Budget left</th></tr>` +
      Object.entries(r.by_campaign).map(([id, c]) => `<tr><td>${esc(c.name)} <span class="muted small">${esc(id)}</span><div class="small muted">${c.terms.rate_per_1k_usd != null ? "$" + c.terms.rate_per_1k_usd + "/1K, min " + fmt(c.terms.min_views) + " views" : "terms unknown"} (${esc(c.terms_source)})</div></td>
        <td class="num">${c.posts}</td><td class="num">${fmt(c.views)}</td><td class="small">${esc(states(c.submissions))}</td><td class="num">${usd(c.estimated_usd)}</td><td class="num">${usd(c.confirmed_usd)}</td>
        <td class="small">${c.min_payout.min_payout_usd != null ? usd(c.min_payout.min_payout_usd) + ": " + pct(c.min_payout.progress_confirmed) + " confirmed, " + pct(c.min_payout.progress_estimated) + " est." + bar(c.min_payout.progress_confirmed) : "–"}</td>
        <td class="num">${c.budget.remaining_usd != null ? usd(c.budget.remaining_usd) : "unknown"}</td></tr>`).join("") + "</table>" : `<div class="empty">No published posts yet.</div>`}</div>
    <div class="grid g2" style="margin-top:14px"><div class="card"><h2>Per post</h2>${r.posts.length ? `<table><tr><th>Clip</th><th>Platform</th><th class="num">Views</th><th>Submission</th><th class="num">Estimate</th><th class="num">Confirmed</th></tr>` +
      r.posts.map(p => `<tr><td>${esc(p.headline)} <span class="muted small">${esc(p.campaign_id)}</span></td><td>${esc(p.platform)}${p.account_key && p.account_key !== "default" ? ":" + esc(p.account_key) : ""}</td><td class="num">${fmt(p.views)}${p.min_views_progress != null && p.min_views_progress < 1 ? `<div class="small muted">${pct(p.min_views_progress)} of min</div>` : ""}</td><td>${esc(p.sub_state || "–")}</td><td class="num">${usd(p.estimate_usd)}</td><td class="num">${usd(p.confirmed_usd)}</td></tr>`).join("") + "</table>" : `<div class="empty">No published posts yet.</div>`}</div>
    <div class="card"><h2>Payments received</h2><div class="row"><input type="number" step="0.01" id="pamt" placeholder="amount USD" style="width:130px"><input type="number" step="0.01" id="pfee" placeholder="fees USD" style="width:110px"><input type="text" id="pnote" placeholder="note" style="width:180px"><button class="btn pri" id="padd">Add</button></div>
      ${r.payments.length ? `<table style="margin-top:10px"><tr><th>Date</th><th class="num">Amount</th><th class="num">Fees</th><th>Note</th></tr>` + r.payments.map(p => `<tr><td>${esc(p.received_at)}</td><td class="num">${usd(p.amount_usd)}</td><td class="num">${usd(p.fees_usd)}</td><td>${esc(p.note)}</td></tr>`).join("") + "</table>" : `<div class="empty" style="margin-top:10px">No payments recorded.</div>`}</div></div>`;
};
V.system = async () => {
  const s = await api("/api/system");
  const st = s.storage;
  return `<div class="grid g2"><div class="card"><h2>Operating mode</h2>
    <div class="row">${["DRY_RUN", "MANUAL_APPROVAL", "AUTOMATIC"].map(m => `<button class="btn ${s.mode === m ? "pri" : ""}" data-mode="${m}">${m.replace("_", " ").toLowerCase()}</button>`).join("")}</div>
    <p class="small muted">Dry run simulates everything. Manual approval publishes only clips you approve. Automatic publishes clips that clear the quality bar, and needs every check (accounts, tests, campaign, organizer permission, your approval).</p>
    <div class="row"><button class="btn" data-c="${s.paused ? "resume" : "pause"}">${s.paused ? "Resume publishing" : "Pause publishing"}</button>
      <button class="btn danger" data-c="${s.stopped ? "unstop" : "stop"}">${s.stopped ? "Release emergency stop" : "Emergency stop"}</button>
      <button class="btn" data-c="tick">Run scheduler now</button></div>
    <div class="small muted" style="margin-top:8px">Last scheduler run: ${esc(s.last_tick || "never")} · production ${s.producing ? "running" : "idle"}</div></div>
    <div class="card"><h2>Storage</h2><div>${st.free_gb} GB free of ${st.total_gb} GB · clips folder ${st.clips_gb} GB</div>
      <table>${Object.entries(st.folders_gb).map(([k, v]) => `<tr><td>${esc(k)}</td><td class="num">${v} GB</td></tr>`).join("")}</table>
      <div class="row" style="margin-top:8px"><button class="btn" data-c="cleanup-dry">Preview cleanup</button><button class="btn" data-c="cleanup">Clean up now</button></div></div>
    <div class="card" style="grid-column:1/-1"><h2>Activity log</h2><table>${s.events.map(e => `<tr><td class="small muted" style="white-space:nowrap">${esc(e.at)}</td><td class="ev-${esc(e.level)}">${esc(e.kind)}</td><td>${esc(e.message)}</td></tr>`).join("") || "<tr><td>No events yet.</td></tr>"}</table></div></div>`;
};

function wire() {
  wireTips();
  document.querySelectorAll("[data-f]").forEach(b => b.onclick = () => { CLIP_FILTER = b.dataset.f; render(); });
  document.querySelectorAll("[data-if]").forEach(b => b.onclick = () => { ITEM_FILTER = b.dataset.if; render(); });
  document.querySelectorAll("[data-item]").forEach(b => b.onclick = () => act("/api/item/" + encodeURIComponent(b.dataset.item), {action: b.dataset.ia}, "Done"));
  document.querySelectorAll("[data-a]").forEach(b => b.onclick = () => act("/api/clip/" + b.dataset.id, {action: b.dataset.a}, "Saved"));
  document.querySelectorAll("[data-save]").forEach(b => b.onclick = () => { const card = $("#c_" + b.dataset.save), body = {};
    card.querySelectorAll("[data-k]").forEach(el => body[el.dataset.k] = el.value); act("/api/clip/" + b.dataset.save, body, "Text saved"); });
  document.querySelectorAll("[data-hook]").forEach(b => b.onclick = () => { const card = $("#c_" + b.dataset.id);
    $("[data-k=yt_title]", card).value = b.dataset.hook.replace(/[“”]/g, "") + b.dataset.suffix; toast("Title filled in: press Save text"); });
  document.querySelectorAll("[data-post]").forEach(b => b.onclick = () => act("/api/post/" + b.dataset.post, {action: b.dataset.pa}, "Done"));
  document.querySelectorAll("[data-sub]").forEach(b => b.onclick = () => act("/api/submission/" + b.dataset.sub, {action: b.dataset.s}, "Saved"));
  document.querySelectorAll("[data-earnsave]").forEach(b => b.onclick = () => { const id = b.dataset.earnsave;
    act("/api/submission/" + id, {confirmed_usd: $(`[data-earn="${id}"]`).value, eligible_views: $(`[data-ev="${id}"]`).value}, "Saved"); });
  document.querySelectorAll("[data-copy]").forEach(b => b.onclick = async () => { await navigator.clipboard.writeText(b.dataset.copy); toast("Link copied"); });
  document.querySelectorAll("[data-mode]").forEach(b => b.onclick = () => { const m = b.dataset.mode;
    if (m === "AUTOMATIC" && !confirm("Automatic mode publishes clips that clear the quality bar without asking you first. Approve?")) return;
    act("/api/control", {action: "mode", mode: m, i_approve: m === "AUTOMATIC"}, "Mode changed"); });
  document.querySelectorAll("[data-c]").forEach(b => b.onclick = async () => { const c = b.dataset.c;
    if (c === "stop" && !confirm("Emergency stop: nothing will upload or move until you release it.")) return;
    if (c.startsWith("cleanup")) { try { const r = await api("/api/control", {action: "cleanup", dry: c === "cleanup-dry"});
      toast((r.result.dry_run ? "Would free " : "Freed ") + r.result.freed_gb + " GB (" + r.result.removed.length + " files)"); render(); } catch (e) { toast(e.message, true); } return; }
    act("/api/control", {action: c}, "Done"); });
  const pr = $("#produce"); if (pr) pr.onclick = () => act("/api/control", {action: "produce"}, "Production started: new clips appear in the library when done");
  const pa = $("#padd"); if (pa) pa.onclick = () => act("/api/payment", {amount_usd: $("#pamt").value, fees_usd: $("#pfee").value, note: $("#pnote").value}, "Payment recorded");
}
function countdowns() { document.querySelectorAll("[data-deadline]").forEach(el => { const left = (Date.parse(el.dataset.deadline) - Date.now()) / 1000;
  el.textContent = left > 0 ? Math.floor(left / 60) + ":" + String(Math.floor(left % 60)).padStart(2, "0") + " left" : "window passed";
  el.classList.toggle("late", left < 300); }); }
async function render() {
  header();
  try { $("#view").innerHTML = await V[TAB](); wire(); countdowns(); }
  catch (e) { $("#view").innerHTML = `<div class="alert bad">${esc(e.message)}</div>`; }
}
setInterval(countdowns, 1000);
setInterval(() => { if (!["clips", "revenue"].includes(TAB) && !document.querySelector("textarea:focus,input:focus")) render(); }, 30000);
render();
