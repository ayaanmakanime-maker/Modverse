import React from "react";
import { AbsoluteFill } from "remotion";
import { Camera, project, Vec3 } from "../../../engine/camera/camera25d";
import { Layer3D, Space } from "../../../engine/camera/Space";
import { ease } from "../../../engine/motion/easing";
import { keys, lerp, tween } from "../../../engine/motion/interp";
import { drift, rand } from "../../../engine/motion/noise";
import { TL } from "../timeline";
import { AnalyticsDash, CalendarApp, ChatApp, MailApp, NotesApp, TaskBoard, Toast, ToolIcon } from "../ui/ForeignTools";
import { serif } from "../type";

/**
 * One continuous 3D space shared by S02 (the problem) and S03 (overload), driven by the absolute
 * frame so the hand-off between the two scenes is seamless.
 *
 *  - each tool arrives on its spoken word; focus racks to it
 *  - "Scattered": the composition spreads, more tools arrive, notifications compete
 *  - "attention": everything is pulled into a single point of light (seed of the Nexus symbol)
 */
const W = (id: string, word: string) => TL.word(id, word);

type Panel = { id: string; pos: Vec3; yaw: number; pitch?: number; roll?: number; w: number; h: number; at: number; el: React.ReactNode; caption?: string; capSide?: "l" | "r"; capBeside?: boolean };

export const FragmentSpace: React.FC<{ abs: number }> = ({ abs }) => {
  const tTasks = W("s02_tasks", "tasks");
  const tMeet = W("s02_meetings", "meetings");
  const tData = W("s02_data", "data");
  const tIdeas = W("s02_ideas", "ideas");
  const tScatter = W("s03_scattered", "scattered");
  const tCount = W("s03_scattered", "countless");
  const tComp = W("s03_scattered", "competing");
  const tAtt = W("s03_scattered", "attention");
  const segEnd = TL.seg("s03_scattered").endFrame;
  const tCollapse = segEnd - 2;
  const tPoint = segEnd + 22;

  const primary: Panel[] = [
    { id: "tasks", pos: [-560, -140, 120], yaw: 16, pitch: -4, roll: -1.5, w: 600, h: 370, at: tTasks, el: <TaskBoard />, caption: "tasks.", capSide: "l" },
    { id: "meet", pos: [600, -230, 380], yaw: -14, pitch: -3, roll: 1.2, w: 560, h: 380, at: tMeet, el: <CalendarApp />, caption: "meetings.", capSide: "r" },
    { id: "data", pos: [-420, 250, 470], yaw: 12, pitch: 5, roll: 1, w: 580, h: 350, at: tData, el: <AnalyticsDash chartAt={tData} />, caption: "data.", capSide: "l" },
    { id: "ideas", pos: [640, 215, 90], yaw: -18, pitch: 4, roll: -2, w: 440, h: 380, at: tIdeas, el: <NotesApp />, caption: "ideas.", capSide: "r", capBeside: true },
  ];
  const secondary: Panel[] = [
    { id: "chat", pos: [-90, -420, 900], yaw: 6, roll: -3, w: 460, h: 330, at: tCount - 4, el: <ChatApp /> },
    { id: "mail", pos: [150, 430, -80], yaw: -8, roll: 2.5, w: 480, h: 300, at: tCount + 2, el: <MailApp /> },
    { id: "board2", pos: [-1050, 40, 1300], yaw: 20, w: 600, h: 370, at: tCount + 8, el: <TaskBoard /> },
    { id: "cal2", pos: [1100, -60, 1400], yaw: -20, w: 560, h: 380, at: tCount + 12, el: <CalendarApp /> },
  ];

  // spread outward on "Scattered", then collapse to a point
  const spread = tween(abs, tScatter - 2, tScatter + 40, 1, 1.22, ease.cinematic);
  const collapse = tween(abs, tCollapse, tPoint, 0, 1, ease.expoIn);
  const place = (p: Vec3, i: number): Vec3 => {
    const s = spread * (1 - collapse);
    const wob = (k: number) => drift(abs, i * 7 + k, 0.012) * 18;
    return [p[0] * s + wob(1), p[1] * s + wob(2), lerp(p[2] + wob(3), 2600, collapse)];
  };

  // camera: slow dolly in, gentle yaw drift; slight roll creep as overload builds
  const camZ = keys(abs, [
    [tTasks - 30, -900],
    [tIdeas + 20, -790],
    [tAtt, -730],
    [tPoint, -520, ease.expoIn],
  ]);
  // the camera follows each arrival, then settles centred as the space fills
  const camX = keys(abs, [
    [tTasks - 30, -160],
    [tTasks + 10, -190],
    [tMeet + 10, 70],
    [tData + 10, -60],
    [tIdeas + 10, 90],
    [tAtt, 0],
  ]);
  const camY = keys(abs, [
    [tTasks - 30, -70],
    [tMeet + 10, -90],
    [tData + 10, 40],
    [tIdeas + 10, 30],
    [tAtt, 0],
  ]);
  const roll = tween(abs, tScatter, tAtt + 10, 0, -0.025, ease.quadInOut) * (1 - collapse);
  const cam: Camera = { pos: [camX + drift(abs, 4, 0.01) * 14, camY + drift(abs, 5, 0.01) * 10, camZ], target: [camX, camY, 600], fov: 56.7, roll };

  // rack focus: to the newest panel; during "competing" it hunts between layers
  const focusTarget = (p: Panel) => project(cam, place(p.pos, 0)).depth;
  const focus = keys(abs, [
    [tTasks, focusTarget(primary[0])],
    [tMeet + 4, focusTarget(primary[1])],
    [tData + 4, focusTarget(primary[2])],
    [tIdeas + 4, focusTarget(primary[3])],
    [tComp, focusTarget(primary[3])],
    [tComp + 8, 1900, ease.quadInOut],
    [tComp + 16, 950, ease.quadInOut],
    [tComp + 24, 1500, ease.quadInOut],
    [tAtt + 4, 1200, ease.quadInOut],
  ]);

  const arrive = (at: number) => tween(abs, at - 2, at + 18, 0, 1, ease.expoOut);
  const rendered = [...primary, ...secondary].map((p, i) => {
    const a = arrive(p.at);
    if (a <= 0) return null;
    const pos = place(p.pos, i);
    // arrive from deeper in space, slightly rotated
    const from: Vec3 = [pos[0] * 1.15, pos[1] * 1.15, pos[2] + 700];
    const at: Vec3 = [lerp(from[0], pos[0], a), lerp(from[1], pos[1], a), lerp(from[2], pos[2], a)];
    const fadeOut = 1 - tween(abs, tPoint - 14, tPoint, 0, 1, ease.quadInOut);
    return (
      <Layer3D key={p.id} at={at} w={p.w} h={p.h} yaw={p.yaw * (1 + (spread - 1) * 2)} pitch={p.pitch ?? 0} roll={(p.roll ?? 0) * spread} opacity={Math.min(1, a * 1.4) * fadeOut} extraBlur={(1 - a) * 12 + collapse * 30}>
        {p.el}
      </Layer3D>
    );
  });

  // floating tool icons far back ("countless tools")
  const icons = Array.from({ length: 9 }, (_, i) => {
    const at = tCount + 4 + i * 2;
    const a = arrive(at);
    if (a <= 0) return null;
    const r = (k: number) => rand(i * 9.13 + k);
    const ring = (i / 9) * Math.PI * 2 + 0.4;
    const base: Vec3 = [Math.cos(ring) * (760 + r(1) * 360), Math.sin(ring) * (380 + r(2) * 160), 650 + r(3) * 700];
    const pos = place(base, 30 + i);
    const badgeP = tween(abs, tComp + (i % 5) * 4, tComp + (i % 5) * 4 + 10, 0, 1, ease.expoOut);
    return (
      <Layer3D key={"ic" + i} at={[pos[0], pos[1], lerp(pos[2] + 600, pos[2], a)]} w={120} h={120} opacity={a * (1 - collapse)} extraBlur={-2}>
        <ToolIcon i={i} size={120} badge={[3, 12, 47, 8, 128, 5, 21][i % 7]} badgeP={badgeP} />
      </Layer3D>
    );
  });

  // notifications compete for attention (screen-space, close to camera)
  const toasts = [
    { app: 1, title: "Calendr", body: "Standup starts in 5 minutes", at: tComp },
    { app: 4, title: "#launch · Ava", body: "@you which doc has the final beta list?", at: tComp + 9 },
    { app: 0, title: "Taskline", body: "3 issues are overdue", at: W("s03_scattered", "your") },
    { app: 5, title: "Mail", body: "Invoice #2291 overdue — action needed", at: tAtt + 2 },
  ];

  // captions — one at a time, editorial italic, anchored to their panel
  const caption = (() => {
    const list = primary;
    const idx = list.reduce((acc, p, i) => (abs >= p.at - 1 ? i : acc), -1);
    if (idx < 0 || abs > tScatter + 6) return null;
    const p = list[idx];
    const pr = project(cam, place(p.pos, idx));
    const next = list[idx + 1]?.at ?? tScatter;
    const inP = tween(abs, p.at - 1, p.at + 14, 0, 1, ease.typeIn);
    const outP = tween(abs, next - 6, next + 2, 0, 1, ease.exit);
    const half = (p.w / 2) * pr.scale;
    const x = p.capSide === "l" ? Math.max(90, pr.x - half) : Math.min(1830, pr.x + half);
    const hh = (p.h / 2) * pr.scale;
    // prefer the side facing the frame centre, but never let the caption leave the frame
    let below = pr.y >= 540;
    if (below && pr.y + hh + 24 + 110 > 1050) below = false;
    if (!below && pr.y - hh - 18 - 110 < 30) below = true;
    return (
      <div
        style={{
          position: "absolute",
          left: p.capBeside ? pr.x - half - 40 : x,
          top: p.capBeside ? pr.y : below ? Math.min(940, pr.y + hh + 24) : Math.max(140, pr.y - hh - 18),
          transform: p.capBeside ? "translate(-100%, -50%)" : `translate(${p.capSide === "l" ? "0" : "-100%"}, ${below ? "0" : "-100%"})`,
          display: "flex",
          alignItems: "baseline",
          gap: 14,
          opacity: inP * (1 - outP),
          filter: `blur(${((1 - inP) * 14 + outP * 10).toFixed(2)}px)`,
          zIndex: 200000,
        }}
      >
        <span style={{ fontFamily: "Manrope", fontWeight: 300, fontSize: 40, letterSpacing: "-0.03em", color: "rgba(238,229,255,0.75)" }}>Your</span>
        <span style={serif(96)}>{p.caption}</span>
      </div>
    );
  })();

  // the point of light everything collapses into
  const pointP = tween(abs, tCollapse + 4, tPoint, 0, 1, ease.expoIn);
  return (
    <AbsoluteFill>
      <Space camera={cam} focus={focus} aperture={0.011} maxBlur={18}>
        {icons}
        {rendered}
        {caption}
        {toasts.map((t, i) => {
          const a = tween(abs, t.at, t.at + 14, 0, 1, ease.expoOut);
          if (a <= 0) return null;
          const out = tween(abs, tCollapse - 4, tCollapse + 14, 0, 1, ease.expoIn);
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                right: 70 + (1 - a) * -440 + out * 300,
                top: 90 + i * 84,
                opacity: Math.min(1, a * 1.5) * (1 - out),
                filter: `blur(${((1 - a) * 8 + out * 16).toFixed(2)}px)`,
                zIndex: 300000,
              }}
            >
              <Toast {...t} />
            </div>
          );
        })}
      </Space>
      {pointP > 0 && (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", zIndex: 400000 }}>
          <div
            style={{
              width: 40 + pointP * 30,
              height: 40 + pointP * 30,
              borderRadius: 200,
              background: "radial-gradient(circle, rgba(255,255,255,1) 0%, rgba(196,160,255,0.9) 22%, rgba(118,56,232,0.45) 50%, rgba(118,56,232,0) 72%)",
              opacity: pointP,
              transform: `scale(${1 + pointP * 1.6})`,
            }}
          />
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
