import React from "react";
import { FONTS } from "../typography/fonts";

/**
 * Product demonstration system — generic UI primitives for believable software interfaces.
 * Brand-specific interfaces (projects/<slug>/ui) are composed from these.
 */

const P: Record<string, string> = {
  home: "M4 11.2 12 4.8l8 6.4V19a1 1 0 0 1-1 1h-4.6v-5.2H9.6V20H5a1 1 0 0 1-1-1Z",
  inbox: "M4 13.2 6.6 5.8h10.8L20 13.2V18a1.2 1.2 0 0 1-1.2 1.2H5.2A1.2 1.2 0 0 1 4 18Z M4 13.2h4.4l1.2 2.2h4.8l1.2-2.2H20",
  task: "M6 4.5h12A1.5 1.5 0 0 1 19.5 6v12a1.5 1.5 0 0 1-1.5 1.5H6A1.5 1.5 0 0 1 4.5 18V6A1.5 1.5 0 0 1 6 4.5Z M8.6 12.3l2.3 2.3 4.6-4.9",
  calendar: "M5.5 5.5h13a1.5 1.5 0 0 1 1.5 1.5v11.5a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 18.5V7a1.5 1.5 0 0 1 1.5-1.5Z M4 10h16 M8.5 3.5v4 M15.5 3.5v4",
  chart: "M4.5 19.5h15 M7.5 16v-4.5 M12 16V7.5 M16.5 16v-6.5",
  bolt: "M13.2 3.5 5.8 13.2h5.6l-1.1 7.3 7.9-10.2h-5.7Z",
  doc: "M7.5 3.5h6.8l4.7 4.7v11.3a1 1 0 0 1-1 1H7.5a1 1 0 0 1-1-1v-15a1 1 0 0 1 1-1Z M14 3.7v4.8h4.8 M9.5 13h6 M9.5 16.5h4.2",
  search: "M10.8 17.1a6.3 6.3 0 1 0 0-12.6 6.3 6.3 0 0 0 0 12.6Z M15.4 15.4 20 20",
  sparkle: "M11 3.5l1.7 4.9 4.9 1.7-4.9 1.7L11 16.7l-1.7-4.9-4.9-1.7 4.9-1.7Z M18 14.2l.8 2.1 2.1.8-2.1.8-.8 2.1-.8-2.1-2.1-.8 2.1-.8Z",
  users: "M9.2 11.6a3.1 3.1 0 1 0 0-6.2 3.1 3.1 0 0 0 0 6.2Z M3.8 19.2c.8-3 2.8-4.6 5.4-4.6s4.6 1.6 5.4 4.6 M16.6 11.4a2.5 2.5 0 1 0 0-5 M16.8 14.6c2 .1 3.4 1.6 4 4.2",
  bell: "M6.5 16.2V11a5.5 5.5 0 0 1 11 0v5.2l1.4 1.8H5.1Z M10.2 20.2a1.9 1.9 0 0 0 3.6 0",
  plus: "M12 5.5v13 M5.5 12h13",
  chevronDown: "M7 10l5 5 5-5",
  chevronRight: "M10 7l5 5-5 5",
  message: "M5 5h14a1 1 0 0 1 1 1v9.5a1 1 0 0 1-1 1h-8.6L6 20v-3.5H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1Z",
  video: "M5 6.5h9.5a1.5 1.5 0 0 1 1.5 1.5v8a1.5 1.5 0 0 1-1.5 1.5H5A1.5 1.5 0 0 1 3.5 16V8A1.5 1.5 0 0 1 5 6.5Z M16 10.6l4.5-2.6v8l-4.5-2.6",
  mail: "M5 6h14a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1Z M4.3 7l7.7 6 7.7-6",
  clock: "M12 20a8 8 0 1 0 0-16 8 8 0 0 0 0 16Z M12 8v4.2l2.8 1.8",
  arrowUp: "M12 18.5v-13 M6.8 10.7 12 5.5l5.2 5.2",
  arrowRight: "M5.5 12h13 M13.3 6.8l5.2 5.2-5.2 5.2",
  check: "M5.5 12.5l4.3 4.3 8.7-9.3",
  dots: "M6 12h.01 M12 12h.01 M18 12h.01",
  flag: "M6 20.5v-16 M6 5h11l-2.2 3.8L17 12.5H6",
  link: "M10 14a4 4 0 0 0 5.7 0l2.8-2.8a4 4 0 0 0-5.7-5.7l-1 1 M14 10a4 4 0 0 0-5.7 0L5.5 12.8a4 4 0 0 0 5.7 5.7l1-1",
  hash: "M9.5 4.5 8 19.5 M16 4.5l-1.5 15 M5 9h14.5 M4.5 15H19",
  sheet: "M5.5 4.5h13a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-13a1 1 0 0 1-1-1v-13a1 1 0 0 1 1-1Z M4.5 9.5h15 M4.5 14.5h15 M10 9.5v10",
  download: "M12 4.5v10 M7.5 10.5 12 15l4.5-4.5 M5 19.5h14",
  send: "M4.5 11.6 19.5 4.5l-5.2 15-3.2-6.3Z M11.1 13.2l8.4-8.7",
  play: "M8 5.5v13l10-6.5Z",
  filter: "M4.5 6h15 M7.5 12h9 M10.5 18h3",
  layers: "M12 4.5l8 4.2-8 4.2-8-4.2Z M4 12.6l8 4.2 8-4.2 M4 16.4l8 4.2 8-4.2",
  grid: "M4.5 4.5h6v6h-6Z M13.5 4.5h6v6h-6Z M4.5 13.5h6v6h-6Z M13.5 13.5h6v6h-6Z",
  star: "M12 4.5l2.3 4.8 5.2.7-3.8 3.6.9 5.2-4.6-2.5-4.6 2.5.9-5.2-3.8-3.6 5.2-.7Z",
  timer: "M12 20.5a7 7 0 1 0 0-14 7 7 0 0 0 0 14Z M12 10v3.6 M9.5 3.5h5",
};
export type IconName = keyof typeof P;

export const Icon: React.FC<{ name: IconName | string; size?: number; color?: string; stroke?: number; fill?: string; style?: React.CSSProperties }> = ({
  name,
  size = 18,
  color = "currentColor",
  stroke = 1.6,
  fill = "none",
  style,
}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{ display: "block", flexShrink: 0, ...style }}>
    <path d={P[name] ?? ""} fill={fill} stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

/** Initials avatar with a stable per-person gradient (no stock photography). */
const AV = [
  ["#F4B8A4", "#D9735B"],
  ["#B9C8FF", "#6B7FE8"],
  ["#C6E8D4", "#5FAF86"],
  ["#F5D7A1", "#D49A3A"],
  ["#D9C2FF", "#9A6BEA"],
  ["#FFC9DD", "#DE6E98"],
  ["#BFE6EE", "#4CA3B8"],
];
export const Avatar: React.FC<{ name: string; size?: number; ring?: string; style?: React.CSSProperties }> = ({ name, size = 28, ring, style }) => {
  const initials = name
    .split(" ")
    .map((s) => s[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();
  let h = 0;
  for (const c of name) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  const [a, b] = AV[h % AV.length];
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: size,
        background: `linear-gradient(135deg, ${a}, ${b})`,
        color: "rgba(20,10,30,0.78)",
        fontFamily: FONTS.ui,
        fontWeight: 650,
        fontSize: size * 0.38,
        letterSpacing: "-0.02em",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        boxShadow: ring ? `0 0 0 2px ${ring}` : undefined,
        flexShrink: 0,
        ...style,
      }}
    >
      {initials}
    </div>
  );
};

export const AvatarStack: React.FC<{ names: string[]; size?: number; ring?: string }> = ({ names, size = 26, ring = "#fff" }) => (
  <div style={{ display: "flex" }}>
    {names.map((n, i) => (
      <Avatar key={n} name={n} size={size} ring={ring} style={{ marginLeft: i ? -size * 0.28 : 0, zIndex: names.length - i }} />
    ))}
  </div>
);

/** Precision crop-marks around a focus card (from the reference's light "lab" scenes). */
export const CropMarks: React.FC<{ w: number; h: number; inset?: number; len?: number; color?: string; width?: number; p?: number }> = ({
  w,
  h,
  inset = -14,
  len = 22,
  color = "#7638E8",
  width = 2.5,
  p = 1,
}) => {
  const L = len * p;
  const x0 = inset, y0 = inset, x1 = w - inset, y1 = h - inset;
  const d = [
    `M ${x0} ${y0 + L} V ${y0} H ${x0 + L}`,
    `M ${x1 - L} ${y0} H ${x1} V ${y0 + L}`,
    `M ${x1} ${y1 - L} V ${y1} H ${x1 - L}`,
    `M ${x0 + L} ${y1} H ${x0} V ${y1 - L}`,
  ].join(" ");
  return (
    <svg width={w} height={h} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", pointerEvents: "none", opacity: Math.min(1, p * 1.5) }}>
      <path d={d} fill="none" stroke={color} strokeWidth={width} strokeLinecap="square" />
    </svg>
  );
};

export const Toggle: React.FC<{ on: number; size?: number; color?: string }> = ({ on, size = 22, color = "#7638E8" }) => {
  const w = size * 1.8;
  return (
    <div
      style={{
        width: w,
        height: size,
        borderRadius: size,
        background: `color-mix(in srgb, ${color} ${Math.round(on * 100)}%, #D9D3E4)`,
        position: "relative",
        flexShrink: 0,
      }}
    >
      <div
        style={{
          position: "absolute",
          top: 2,
          left: 2 + on * (w - size),
          width: size - 4,
          height: size - 4,
          borderRadius: size,
          background: "#fff",
          boxShadow: "0 1px 3px rgba(20,10,40,0.25)",
        }}
      />
    </div>
  );
};

export const Checkbox: React.FC<{ checked: number; size?: number; color?: string; border?: string }> = ({ checked, size = 18, color = "#7638E8", border = "#CFC6DE" }) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: size * 0.3,
      border: `1.6px solid ${checked > 0.5 ? color : border}`,
      background: checked > 0 ? `color-mix(in srgb, ${color} ${Math.round(checked * 100)}%, transparent)` : "transparent",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      flexShrink: 0,
    }}
  >
    {checked > 0.05 && (
      <svg width={size * 0.75} height={size * 0.75} viewBox="0 0 24 24">
        <path d={P.check} fill="none" stroke="#fff" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={`${checked} 1`} />
      </svg>
    )}
  </div>
);

/** OS-style pointer. `press` 0..1 adds a click squash. */
export const Cursor: React.FC<{ x: number; y: number; press?: number; opacity?: number; scale?: number }> = ({ x, y, press = 0, opacity = 1, scale = 1 }) => (
  <svg
    width={28}
    height={28}
    viewBox="0 0 28 28"
    style={{ position: "absolute", left: x, top: y, transform: `scale(${scale * (1 - press * 0.12)})`, transformOrigin: "4px 3px", opacity, overflow: "visible", zIndex: 50 }}
  >
    <path d="M4 3 L4 22 L9.2 17.4 L12.6 25 L16 23.4 L12.7 16 L20 16 Z" fill="#141019" stroke="#fff" strokeWidth={1.6} strokeLinejoin="round" />
  </svg>
);

export const Chip: React.FC<{ children: React.ReactNode; bg?: string; color?: string; style?: React.CSSProperties }> = ({
  children,
  bg = "rgba(118,56,232,0.1)",
  color = "#5B25C9",
  style,
}) => (
  <span
    style={{
      display: "inline-flex",
      alignItems: "center",
      gap: 5,
      padding: "3px 8px",
      borderRadius: 6,
      background: bg,
      color,
      fontFamily: FONTS.ui,
      fontWeight: 560,
      fontSize: 12,
      letterSpacing: "-0.005em",
      whiteSpace: "nowrap",
      ...style,
    }}
  >
    {children}
  </span>
);
