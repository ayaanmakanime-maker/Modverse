import React from "react";
import { BarChart, Ring } from "../../../engine/charts";
import { ease } from "../../../engine/motion/easing";
import { tween } from "../../../engine/motion/interp";
import { Avatar, AvatarStack, Checkbox, Chip, Cursor, Icon } from "../../../engine/product/kit";
import { FONTS } from "../../../engine/typography/fonts";
import { NexusSymbol } from "../brand/NexusSymbol";
import { C } from "../brand/tokens";
import { MEETINGS, TASKS, TEAM, VELOCITY, WEEKS } from "./data";

/**
 * The Nexus desktop application (dark theme), 1600×1000.
 * Content is static by default; scenes drive live interactions through `t` (local frames) and can
 * displace individual modules through `mods` (used when scattered tools dock into the workspace).
 */
export type AppTimes = {
  ring?: number;
  bars?: number;
  check?: number;
  aiType?: number;
  presence?: number;
  timeline?: number;
};
export type ModStyle = React.CSSProperties | undefined;

const ui = (size: number, weight = 450, color: string = C.appText): React.CSSProperties => ({
  fontFamily: FONTS.ui,
  fontSize: size,
  fontWeight: weight,
  color,
  letterSpacing: size > 18 ? "-0.02em" : "-0.006em",
});

export const APP_W = 1600;
export const APP_H = 1000;
/** Where the sidebar logo sits inside the app (used for the S04→S05 match cut). */
export const APP_LOGO = { x: 26, y: 66, size: 26 };

const Card: React.FC<{ title: string; right?: React.ReactNode; style?: React.CSSProperties; children: React.ReactNode; icon?: string }> = ({ title, right, style, children, icon }) => (
  <div
    style={{
      background: C.appSurface,
      border: `1px solid ${C.appLine}`,
      borderRadius: 12,
      padding: "16px 18px",
      boxShadow: "0 1px 0 rgba(255,255,255,0.03) inset",
      ...style,
    }}
  >
    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 14 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        {icon && <Icon name={icon} size={16} color={C.appMuted} />}
        <span style={ui(14, 560)}>{title}</span>
      </div>
      {right}
    </div>
    {children}
  </div>
);

const NavItem: React.FC<{ icon: string; label: string; count?: number; active?: boolean }> = ({ icon, label, count, active }) => (
  <div
    style={{
      display: "flex",
      alignItems: "center",
      gap: 11,
      padding: "7px 10px",
      borderRadius: 8,
      background: active ? "rgba(172,116,255,0.12)" : "transparent",
      color: active ? C.appText : C.appMuted,
    }}
  >
    <Icon name={icon} size={17} color={active ? C.soft : C.appMuted} />
    <span style={ui(13.5, active ? 560 : 470, active ? C.appText : C.appMuted)}>{label}</span>
    {count !== undefined && (
      <span style={{ ...ui(11.5, 560, active ? C.soft : C.appFaint), marginLeft: "auto", fontVariantNumeric: "tabular-nums" }}>{count}</span>
    )}
  </div>
);

export const Sidebar: React.FC = () => (
  <div style={{ width: 248, borderRight: `1px solid ${C.appLine}`, padding: "14px 12px", display: "flex", flexDirection: "column", gap: 2, background: "#0B0911" }}>
    <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "6px 10px 14px" }}>
      <div style={{ width: 30, height: 30, borderRadius: 8, background: "#1C1430", display: "flex", alignItems: "center", justifyContent: "center", border: `1px solid ${C.appLine2}` }}>
        <NexusSymbol size={22} bg="#1C1430" idSuffix="sb" />
      </div>
      <div style={{ display: "flex", flexDirection: "column" }}>
        <span style={ui(13.5, 600)}>Northwind Studio</span>
        <span style={ui(11.5, 450, C.appFaint)}>Team plan · 24 members</span>
      </div>
      <Icon name="chevronDown" size={15} color={C.appFaint} style={{ marginLeft: "auto" }} />
    </div>
    <NavItem icon="home" label="Home" />
    <NavItem icon="inbox" label="Inbox" count={4} />
    <NavItem icon="task" label="My tasks" count={12} />
    <NavItem icon="video" label="Meetings" />
    <NavItem icon="chart" label="Insights" />
    <NavItem icon="bolt" label="Automations" />
    <NavItem icon="doc" label="Docs" />
    <div style={{ ...ui(11.5, 560, C.appFaint), padding: "18px 10px 6px" }}>Projects</div>
    {[
      ["Atlas launch", C.soft, true],
      ["Brand refresh", "#E2A03F", false],
      ["Q4 planning", "#3FB984", false],
      ["Mobile app v2", "#4E7BF2", false],
    ].map(([n, c, a]) => (
      <div key={n as string} style={{ display: "flex", alignItems: "center", gap: 11, padding: "7px 10px", borderRadius: 8, background: a ? "rgba(255,255,255,0.04)" : undefined }}>
        <div style={{ width: 9, height: 9, borderRadius: 3, background: c as string }} />
        <span style={ui(13.5, a ? 560 : 470, a ? C.appText : C.appMuted)}>{n as string}</span>
      </div>
    ))}
    <div style={{ marginTop: "auto", padding: 12, borderRadius: 10, background: "linear-gradient(160deg, rgba(118,56,232,0.22), rgba(118,56,232,0.06))", border: `1px solid rgba(172,116,255,0.18)` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        <Icon name="sparkle" size={16} color={C.soft} />
        <span style={ui(13, 600)}>Nexus AI</span>
      </div>
      <div style={{ ...ui(12, 450, C.appMuted), marginTop: 6, lineHeight: 1.45 }}>Saved your team 11.5 hours this week.</div>
    </div>
  </div>
);

const TopBar: React.FC = () => (
  <div style={{ height: 50, borderBottom: `1px solid ${C.appLine}`, display: "flex", alignItems: "center", padding: "0 18px", gap: 14, background: "#0C0A12" }}>
    <div style={{ display: "flex", gap: 8 }}>
      {["#4A4258", "#4A4258", "#4A4258"].map((c, i) => (
        <div key={i} style={{ width: 11, height: 11, borderRadius: 11, background: c }} />
      ))}
    </div>
    <div style={{ ...ui(13, 470, C.appFaint), marginLeft: 196, display: "flex", alignItems: "center", gap: 8 }}>
      Projects <Icon name="chevronRight" size={13} color={C.appFaint} /> <span style={{ color: C.appText }}>Atlas launch</span>
    </div>
    <div
      style={{
        marginLeft: "auto",
        width: 360,
        height: 32,
        borderRadius: 8,
        background: "rgba(255,255,255,0.04)",
        border: `1px solid ${C.appLine}`,
        display: "flex",
        alignItems: "center",
        gap: 9,
        padding: "0 11px",
      }}
    >
      <Icon name="search" size={15} color={C.appFaint} />
      <span style={ui(13, 450, C.appFaint)}>Search or ask Nexus…</span>
      <span style={{ ...ui(11, 560, C.appFaint), marginLeft: "auto", border: `1px solid ${C.appLine2}`, borderRadius: 5, padding: "1px 6px" }}>⌘K</span>
    </div>
    <div style={{ marginLeft: "auto", display: "flex", alignItems: "center", gap: 16 }}>
      <AvatarStack names={TEAM.slice(0, 4)} size={26} ring="#0C0A12" />
      <div style={{ ...ui(13, 600, "#fff"), background: C.primary, borderRadius: 8, padding: "6px 13px" }}>Share</div>
      <Icon name="bell" size={18} color={C.appMuted} />
    </div>
  </div>
);

export const ProgressCard: React.FC<{ f: number; at?: number; style?: React.CSSProperties }> = ({ at = 0, style }) => (
  <Card title="Launch readiness" icon="flag" right={<Chip bg="rgba(63,185,132,0.14)" color="#56D39C">On track</Chip>} style={style}>
    <div style={{ display: "flex", gap: 22, alignItems: "center" }}>
      <div style={{ position: "relative", width: 116, height: 116 }}>
        <Ring value={0.68} size={116} stroke={10} color={C.soft} track="rgba(172,116,255,0.13)" at={at} dur={46} />
        <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
          <span style={{ ...ui(28, 620), letterSpacing: "-0.04em" }}>68%</span>
          <span style={ui(11.5, 450, C.appFaint)}>complete</span>
        </div>
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 11, flex: 1 }}>
        {[
          ["Design freeze", "Done", "#56D39C"],
          ["Private beta", "Fri, Oct 10", C.soft],
          ["Public launch", "Oct 24", C.appMuted],
        ].map(([a, b, c]) => (
          <div key={a} style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 9 }}>
              <div style={{ width: 7, height: 7, borderRadius: 7, background: c }} />
              <span style={ui(13, 480)}>{a}</span>
            </div>
            <span style={ui(12.5, 480, C.appMuted)}>{b}</span>
          </div>
        ))}
        <div style={{ ...ui(12, 450, C.appFaint), borderTop: `1px solid ${C.appLine}`, paddingTop: 10 }}>42 of 62 tasks complete</div>
      </div>
    </div>
  </Card>
);

export const VelocityCard: React.FC<{ at?: number; style?: React.CSSProperties; theme?: "dark" | "light" }> = ({ at = 0, style }) => (
  <Card title="Tasks completed per week" icon="chart" right={<Chip bg="rgba(172,116,255,0.13)" color={C.soft}>+18% vs last sprint</Chip>} style={style}>
    <div style={{ display: "flex", alignItems: "flex-end", gap: 16 }}>
      <div style={{ display: "flex", flexDirection: "column", gap: 2, minWidth: 72 }}>
        <span style={{ ...ui(34, 620), letterSpacing: "-0.045em" }}>38</span>
        <span style={ui(12, 450, C.appFaint)}>this week</span>
      </div>
      <div style={{ flex: 1 }}>
        <BarChart data={VELOCITY} w={330} h={92} at={at} step={2} max={40} colors={(i) => (i === VELOCITY.length - 1 ? C.soft : "rgba(172,116,255,0.28)")} radius={4} gap={0.42} />
        <div style={{ display: "flex", justifyContent: "space-between", marginTop: 7 }}>
          {WEEKS.map((w, i) => (
            <span key={i} style={{ ...ui(10, 450, C.appFaint), width: 32, textAlign: "center" }}>{i % 2 === 0 || i === WEEKS.length - 1 ? w : ""}</span>
          ))}
        </div>
      </div>
    </div>
  </Card>
);

export const TasksCard: React.FC<{ f: number; check?: number; style?: React.CSSProperties; rows?: number; cursor?: { p: number; press: number; o: number } }> = ({
  f,
  check,
  style,
  rows = 5,
  cursor,
}) => (
  <Card
    title="Tasks"
    icon="task"
    right={
      <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
        <span style={ui(12, 480, C.appFaint)}>Sort: Priority</span>
        <Icon name="plus" size={16} color={C.appMuted} />
      </div>
    }
    style={style}
  >
    <div style={{ display: "flex", flexDirection: "column" }}>
      {TASKS.slice(0, rows).map((t, i) => {
        const c = i === 0 && check !== undefined ? tween(f, check, check + 10, 0, 1, ease.cubicOut) : t.done ? 1 : 0;
        return (
          <div key={t.title} style={{ display: "flex", alignItems: "center", gap: 12, padding: "9px 2px", borderTop: i ? `1px solid ${C.appLine}` : undefined, position: "relative" }}>
            <Checkbox checked={c} size={17} color={C.primary} border="#4A4258" />
            {i === 0 && cursor && cursor.o > 0 && (
              <Cursor x={6 + (1 - cursor.p) * 340} y={8 + (1 - cursor.p) * 230} press={cursor.press} opacity={cursor.o} scale={1.1} />
            )}
            <span style={{ ...ui(13.5, 480, c > 0.5 ? C.appFaint : C.appText), textDecoration: c > 0.5 ? "line-through" : undefined, flex: 1 }}>{t.title}</span>
            <Chip bg={`color-mix(in srgb, ${t.tagColor} 16%, transparent)`} color={t.tagColor}>
              {t.tag}
            </Chip>
            <span style={{ ...ui(12.5, 480, t.due === "Today" ? "#F08A7E" : C.appMuted), width: 56, textAlign: "right" }}>{t.due}</span>
            <Avatar name={t.who} size={22} />
          </div>
        );
      })}
    </div>
  </Card>
);

const STREAMS: Array<[string, number, number, string, string]> = [
  ["Design", 0, 0.42, "#AC74FF", "Onboarding v2"],
  ["Engineering", 0.12, 0.78, "#7C8CF8", "Checkout + API"],
  ["Beta program", 0.5, 0.86, "#56D39C", "200 teams"],
  ["Marketing", 0.6, 1.0, "#E2A03F", "Launch campaign"],
];
export const TimelineCard: React.FC<{ style?: React.CSSProperties; at?: number; f?: number }> = ({ style, at, f = 0 }) => (
  <Card title="Timeline" icon="layers" right={<span style={ui(12, 480, C.appFaint)}>Sep 8 – Oct 24</span>} style={style}>
    <div style={{ position: "relative", display: "flex", flexDirection: "column", gap: 9 }}>
      {STREAMS.map(([n, a, b, c, label], i) => {
        const p = at === undefined ? 1 : tween(f, at + i * 3, at + i * 3 + 22, 0, 1, ease.quintOut);
        return (
          <div key={n} style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <span style={{ ...ui(12.5, 500, C.appMuted), width: 92 }}>{n}</span>
            <div style={{ flex: 1, position: "relative", height: 20 }}>
              <div style={{ position: "absolute", left: `${a * 100}%`, width: `${(b - a) * 100 * p}%`, top: 0, bottom: 0, borderRadius: 6, background: `color-mix(in srgb, ${c} 24%, transparent)`, border: `1px solid color-mix(in srgb, ${c} 45%, transparent)`, display: "flex", alignItems: "center", paddingLeft: 8, overflow: "hidden" }}>
                <span style={ui(11, 560, c)}>{label}</span>
              </div>
            </div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: `calc(104px + ${0.68 * 100}% * (1 - 104 / 900))`, top: -6, bottom: -6, width: 1.5, background: C.soft, opacity: 0.8 }} />
    </div>
  </Card>
);

export const MeetingsCard: React.FC<{ style?: React.CSSProperties }> = ({ style }) => (
  <Card title="Today" icon="calendar" right={<span style={ui(12, 480, C.appFaint)}>Thu, Oct 9</span>} style={style}>
    <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
      {MEETINGS.map((m) => (
        <div key={m.title} style={{ display: "flex", gap: 12, alignItems: "stretch" }}>
          <span style={{ ...ui(12.5, 520, C.appMuted), width: 42, paddingTop: 2, fontVariantNumeric: "tabular-nums" }}>{m.time}</span>
          <div
            style={{
              flex: 1,
              borderRadius: 8,
              padding: "8px 11px",
              background: m.live ? "rgba(118,56,232,0.2)" : "rgba(255,255,255,0.03)",
              borderLeft: `3px solid ${m.live ? C.soft : m.done ? "#4A4258" : "#7A7290"}`,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <span style={ui(13, 560, m.done ? C.appMuted : C.appText)}>{m.title}</span>
              {m.live && <Chip bg="rgba(172,116,255,0.2)" color={C.soft} style={{ fontSize: 10.5, padding: "1px 6px" }}>in 20 min</Chip>}
              {m.done && <Chip bg="rgba(63,185,132,0.12)" color="#56D39C" style={{ fontSize: 10.5, padding: "1px 6px" }}>Summary ready</Chip>}
            </div>
            <span style={ui(11.5, 450, C.appFaint)}>{m.meta}</span>
          </div>
        </div>
      ))}
    </div>
  </Card>
);

export const AIPanel: React.FC<{ f: number; typeAt?: number; style?: React.CSSProperties }> = ({ f, typeAt, style }) => {
  const reply = "The design review produced 3 action items. I've assigned owners and added them to Atlas launch with due dates.";
  const n = typeAt === undefined ? reply.length : Math.floor(tween(f, typeAt, typeAt + 52, 0, reply.length, ease.linear));
  const showActions = typeAt === undefined ? 1 : tween(f, typeAt + 50, typeAt + 62, 0, 1, ease.cubicOut);
  return (
    <div style={{ width: 352, borderLeft: `1px solid ${C.appLine}`, display: "flex", flexDirection: "column", background: "#0B0911", ...style }}>
      <div style={{ height: 52, display: "flex", alignItems: "center", gap: 9, padding: "0 18px", borderBottom: `1px solid ${C.appLine}` }}>
        <Icon name="sparkle" size={17} color={C.soft} />
        <span style={ui(14, 600)}>Nexus AI</span>
        <span style={{ ...ui(11.5, 480, C.appFaint), marginLeft: "auto" }}>Atlas launch</span>
      </div>
      <div style={{ padding: 18, display: "flex", flexDirection: "column", gap: 16, flex: 1 }}>
        <div style={{ alignSelf: "flex-end", maxWidth: 250, background: "rgba(255,255,255,0.06)", borderRadius: "12px 12px 4px 12px", padding: "9px 12px", ...ui(13, 470) }}>
          What came out of this morning's design review?
        </div>
        <div style={{ display: "flex", gap: 10 }}>
          <div style={{ width: 26, height: 26, borderRadius: 8, background: "#1C1430", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
            <NexusSymbol size={17} bg="#1C1430" idSuffix="ai" />
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            <span style={{ ...ui(13, 460), lineHeight: 1.5, minHeight: 58 }}>
              {reply.slice(0, n)}
              {n < reply.length && <span style={{ display: "inline-block", width: 7, height: 14, background: C.soft, marginLeft: 2, verticalAlign: "-2px", opacity: Math.floor(f / 8) % 2 ? 1 : 0.2 }} />}
            </span>
            <div style={{ display: "flex", flexDirection: "column", gap: 6, opacity: showActions, transform: `translateY(${(1 - showActions) * 8}px)` }}>
              {["Finalise onboarding screens", "Ship beta to 200 users", "Draft launch email"].map((a, i) => (
                <div key={a} style={{ display: "flex", alignItems: "center", gap: 8, padding: "7px 10px", borderRadius: 8, border: `1px solid ${C.appLine2}`, background: "rgba(255,255,255,0.02)" }}>
                  <Icon name="check" size={14} color="#56D39C" stroke={2.2} />
                  <span style={ui(12.5, 480)}>{a}</span>
                  <Avatar name={TASKS[i].who} size={18} style={{ marginLeft: "auto" }} />
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
      <div style={{ margin: 16, height: 42, borderRadius: 10, border: `1px solid ${C.appLine2}`, display: "flex", alignItems: "center", padding: "0 12px", gap: 9 }}>
        <span style={ui(13, 450, C.appFaint)}>Ask Nexus anything…</span>
        <div style={{ marginLeft: "auto", width: 26, height: 26, borderRadius: 7, background: C.primary, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <Icon name="arrowUp" size={15} color="#fff" stroke={2} />
        </div>
      </div>
    </div>
  );
};

/** A grid cell that shows a dashed "empty slot" while its module is away. */
const Slot: React.FC<{ ghost: number; children: React.ReactNode }> = ({ ghost, children }) => (
  <div style={{ position: "relative", display: "flex", flexDirection: "column", minHeight: 0 }}>
    {ghost > 0.01 && (
      <div style={{ position: "absolute", inset: 0, borderRadius: 12, border: `1.5px dashed rgba(172,116,255,${0.28 * ghost})`, background: `rgba(118,56,232,${0.04 * ghost})` }} />
    )}
    {children}
  </div>
);

export const NexusApp: React.FC<{
  f: number;
  t?: AppTimes;
  mods?: Record<string, ModStyle>;
  ghost?: number;
  style?: React.CSSProperties;
  overlay?: React.ReactNode;
  cursor?: { p: number; press: number; o: number };
}> = ({ f, t = {}, mods = {}, ghost = 0, style, overlay, cursor }) => (
  <div
    style={{
      width: APP_W,
      height: APP_H,
      borderRadius: 14,
      overflow: "hidden",
      background: C.appBg,
      border: `1px solid ${C.appLine2}`,
      display: "flex",
      flexDirection: "column",
      position: "relative",
      boxShadow: "0 60px 140px rgba(0,0,0,0.55), 0 0 0 1px rgba(0,0,0,0.6)",
      ...style,
    }}
  >
    <TopBar />
    <div style={{ display: "flex", flex: 1, minHeight: 0 }}>
      <Sidebar />
      <div style={{ flex: 1, padding: "22px 26px", display: "flex", flexDirection: "column", gap: 18, minWidth: 0 }}>
        <div style={{ display: "flex", alignItems: "flex-end", justifyContent: "space-between" }}>
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
              <span style={{ ...ui(27, 640), letterSpacing: "-0.035em" }}>Atlas launch</span>
              <Chip bg="rgba(63,185,132,0.14)" color="#56D39C">On track</Chip>
            </div>
            <span style={ui(13, 450, C.appMuted)}>Sep 8 – Oct 24 · 6 members · Updated just now</span>
          </div>
          <div style={{ display: "flex", gap: 20, ...ui(13.5, 520, C.appMuted) }}>
            {["Overview", "Board", "Timeline", "Docs", "Insights"].map((x, i) => (
              <span key={x} style={{ color: i === 0 ? C.appText : C.appMuted, borderBottom: i === 0 ? `2px solid ${C.soft}` : "2px solid transparent", paddingBottom: 6 }}>
                {x}
              </span>
            ))}
          </div>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
          <Slot ghost={ghost}>
            <ProgressCard f={f} at={t.ring} style={{ flex: 1, ...mods.progress }} />
          </Slot>
          <Slot ghost={ghost}>
            <VelocityCard at={t.bars} style={{ flex: 1, ...mods.velocity }} />
          </Slot>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "1.45fr 1fr", gap: 16 }}>
          <Slot ghost={ghost}>
            <TasksCard f={f} check={t.check} cursor={cursor} style={{ flex: 1, ...mods.tasks }} />
          </Slot>
          <Slot ghost={ghost}>
            <MeetingsCard style={{ flex: 1, ...mods.meetings }} />
          </Slot>
        </div>
        <Slot ghost={ghost}>
          <TimelineCard f={f} at={t.timeline} style={{ ...mods.timeline }} />
        </Slot>
        <div style={{ marginTop: "auto", display: "flex", alignItems: "center", gap: 10, ...ui(12.5, 470, C.appMuted), opacity: t.presence === undefined ? 1 : tween(f, t.presence, t.presence + 12, 0, 1) }}>
          <Avatar name="Maya Chen" size={20} />
          <span>
            <span style={{ color: C.appText }}>Maya</span> is editing <span style={{ color: C.appText }}>Launch brief</span>
          </span>
          <span style={{ width: 6, height: 6, borderRadius: 6, background: "#56D39C" }} />
        </div>
      </div>
      <AIPanel f={f} typeAt={t.aiType} style={mods.ai} />
    </div>
    {overlay}
  </div>
);
