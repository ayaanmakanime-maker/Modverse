import React from "react";
import { LineChart } from "../../../engine/charts";
import { Avatar, Icon } from "../../../engine/product/kit";
import { FONTS } from "../../../engine/typography/fonts";

/**
 * The scattered tools of Scene 02/03. Deliberately fictional third-party products, each with its own
 * design language (accent colour, theme, density, radius) so the fragmentation reads instantly —
 * and so none of them looks like Nexus.
 */
const T = (size: number, weight = 450, color = "#1B1D24", family: string = FONTS.ui): React.CSSProperties => ({
  fontFamily: family,
  fontSize: size,
  fontWeight: weight,
  color,
  letterSpacing: "-0.005em",
  whiteSpace: "nowrap",
});

const Frame: React.FC<{ w: number; h: number; bg: string; radius?: number; border?: string; children: React.ReactNode; shadow?: string }> = ({
  w,
  h,
  bg,
  radius = 10,
  border = "rgba(0,0,0,0.08)",
  children,
  shadow = "0 30px 80px rgba(0,0,0,0.45)",
}) => (
  <div style={{ width: w, height: h, background: bg, borderRadius: radius, border: `1px solid ${border}`, overflow: "hidden", boxShadow: shadow, display: "flex", flexDirection: "column" }}>
    {children}
  </div>
);

export const TOOL_ICONS: Array<{ id: string; bg: string; icon: string; color: string }> = [
  { id: "taskline", bg: "#2F6BFF", icon: "task", color: "#fff" },
  { id: "calendr", bg: "#FF7A45", icon: "calendar", color: "#fff" },
  { id: "metricly", bg: "#14323A", icon: "chart", color: "#2BD4BD" },
  { id: "ideas", bg: "#FFD66B", icon: "doc", color: "#5A4300" },
  { id: "chat", bg: "#1E9E64", icon: "message", color: "#fff" },
  { id: "mail", bg: "#E8453C", icon: "mail", color: "#fff" },
  { id: "sheets", bg: "#0F8A4F", icon: "sheet", color: "#fff" },
  { id: "files", bg: "#5B6270", icon: "layers", color: "#fff" },
  { id: "video", bg: "#2D8CFF", icon: "video", color: "#fff" },
];

export const ToolIcon: React.FC<{ i: number; size?: number; badge?: number; badgeP?: number }> = ({ i, size = 88, badge, badgeP = 1 }) => {
  const t = TOOL_ICONS[i % TOOL_ICONS.length];
  return (
    <div style={{ position: "relative", width: size, height: size }}>
      <div
        style={{
          width: size,
          height: size,
          borderRadius: size * 0.24,
          background: `linear-gradient(160deg, color-mix(in srgb, ${t.bg} 82%, white), ${t.bg})`,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          boxShadow: `0 ${size * 0.18}px ${size * 0.4}px rgba(0,0,0,0.38), inset 0 1px 0 rgba(255,255,255,0.25)`,
        }}
      >
        <Icon name={t.icon} size={size * 0.5} color={t.color} stroke={1.9} />
      </div>
      {badge !== undefined && badgeP > 0.01 && (
        <div
          style={{
            position: "absolute",
            top: -size * 0.1,
            right: -size * 0.12,
            minWidth: size * 0.34,
            height: size * 0.34,
            borderRadius: size,
            background: "#F0473C",
            color: "#fff",
            ...T(size * 0.19, 700, "#fff"),
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            padding: `0 ${size * 0.08}px`,
            transform: `scale(${badgeP})`,
            boxShadow: "0 4px 10px rgba(0,0,0,0.35)",
          }}
        >
          {badge}
        </div>
      )}
    </div>
  );
};

/** "Taskline" — a light, blue Kanban tool. */
export const TaskBoard: React.FC = () => {
  const col = (title: string, n: number, cards: Array<[string, string, string]>) => (
    <div style={{ flex: 1, background: "#F2F4F8", borderRadius: 8, padding: 10, display: "flex", flexDirection: "column", gap: 8 }}>
      <div style={{ display: "flex", justifyContent: "space-between" }}>
        <span style={T(12.5, 650, "#3A3F4B")}>{title}</span>
        <span style={T(12, 600, "#8A90A0")}>{n}</span>
      </div>
      {cards.map(([t, tag, c]) => (
        <div key={t} style={{ background: "#fff", borderRadius: 6, padding: "9px 10px", boxShadow: "0 1px 2px rgba(20,30,60,0.12)", display: "flex", flexDirection: "column", gap: 7 }}>
          <span style={{ ...T(12.5, 520), whiteSpace: "normal", lineHeight: 1.3 }}>{t}</span>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
            <span style={{ ...T(10.5, 650, c), background: `color-mix(in srgb, ${c} 14%, white)`, padding: "2px 6px", borderRadius: 4 }}>{tag}</span>
            <div style={{ width: 18, height: 18, borderRadius: 9, background: "#D5DBE8" }} />
          </div>
        </div>
      ))}
    </div>
  );
  return (
    <Frame w={600} h={370} bg="#FFFFFF">
      <div style={{ height: 44, display: "flex", alignItems: "center", gap: 10, padding: "0 14px", borderBottom: "1px solid #E7EAF0" }}>
        <div style={{ width: 22, height: 22, borderRadius: 6, background: "#2F6BFF", display: "flex", alignItems: "center", justifyContent: "center" }}>
          <Icon name="task" size={14} color="#fff" stroke={2.2} />
        </div>
        <span style={T(14, 700)}>Taskline</span>
        <span style={T(13, 500, "#8A90A0")}>/ Sprint 14</span>
        <span style={{ ...T(12, 650, "#fff"), marginLeft: "auto", background: "#2F6BFF", padding: "5px 10px", borderRadius: 6 }}>+ New issue</span>
      </div>
      <div style={{ flex: 1, display: "flex", gap: 10, padding: 12 }}>
        {col("To do", 14, [
          ["Update onboarding copy", "Content", "#2F6BFF"],
          ["Fix export timeout", "Bug", "#E5484D"],
        ])}
        {col("In progress", 6, [
          ["Billing settings page", "Frontend", "#8E4EC6"],
          ["Beta invite flow", "Growth", "#12A594"],
        ])}
        {col("Done", 31, [["Audit event names", "Data", "#F76B15"]])}
      </div>
    </Frame>
  );
};

/** "Calendr" — a white week view with warm accents. */
export const CalendarApp: React.FC = () => {
  const days = ["Mon 6", "Tue 7", "Wed 8", "Thu 9", "Fri 10"];
  const ev: Array<[number, number, number, string, string]> = [
    [0, 0.5, 1, "Sprint planning", "#FF7A45"],
    [0, 3, 0.8, "1:1 Leo", "#7C8CF8"],
    [1, 1.2, 1.5, "Customer call", "#2BB3A3"],
    [2, 0.2, 0.8, "Standup", "#FF7A45"],
    [2, 2.4, 1.2, "Design review", "#E35D9A"],
    [3, 1.5, 0.6, "Standup", "#FF7A45"],
    [3, 2.6, 1.6, "Investor update", "#7C8CF8"],
    [4, 0.6, 1.0, "Beta go/no-go", "#2BB3A3"],
    [4, 3.0, 1.0, "Retro", "#E35D9A"],
  ];
  const H = 56;
  return (
    <Frame w={560} h={380} bg="#FFFFFF" radius={14}>
      <div style={{ height: 46, display: "flex", alignItems: "center", padding: "0 16px", gap: 10, borderBottom: "1px solid #EEE" }}>
        <span style={T(16, 700)}>October</span>
        <span style={T(16, 400, "#999")}>2025</span>
        <span style={{ ...T(12, 600, "#FF7A45"), marginLeft: "auto", border: "1px solid #FFD2BF", padding: "3px 9px", borderRadius: 20 }}>Today</span>
      </div>
      <div style={{ display: "flex", padding: "8px 10px 0 46px" }}>
        {days.map((d) => (
          <span key={d} style={{ ...T(12, 600, d.startsWith("Thu") ? "#FF7A45" : "#666"), flex: 1, textAlign: "center" }}>
            {d}
          </span>
        ))}
      </div>
      <div style={{ position: "relative", flex: 1, margin: "6px 10px 0 0" }}>
        {[9, 10, 11, 12, 13].map((h, i) => (
          <div key={h} style={{ position: "absolute", left: 0, right: 0, top: i * H, borderTop: "1px solid #F1F1F1", display: "flex" }}>
            <span style={{ ...T(10.5, 500, "#AAA"), width: 40, textAlign: "right", marginTop: -7, background: "#fff" }}>{h}:00</span>
          </div>
        ))}
        {ev.map(([d, start, len, title, c], i) => (
          <div
            key={i}
            style={{
              position: "absolute",
              left: 48 + d * 100,
              width: 92,
              top: start * H,
              height: len * H - 3,
              background: `color-mix(in srgb, ${c} 18%, white)`,
              borderLeft: `3px solid ${c}`,
              borderRadius: 5,
              padding: "4px 6px",
              ...T(11, 600, `color-mix(in srgb, ${c} 70%, black)`),
              overflow: "hidden",
            }}
          >
            {title}
          </div>
        ))}
      </div>
    </Frame>
  );
};

/** "Metricly" — a dark slate analytics dashboard with teal accents. */
export const AnalyticsDash: React.FC<{ chartAt?: number }> = ({ chartAt = -100 }) => (
  <Frame w={580} h={350} bg="#161C25" border="#33404F" radius={8} shadow="0 30px 80px rgba(0,0,0,0.5), 0 0 0 1px rgba(120,150,180,0.08)">
    <div style={{ height: 42, display: "flex", alignItems: "center", gap: 10, padding: "0 16px", borderBottom: "1px solid #1F2731" }}>
      <Icon name="chart" size={17} color="#2BD4BD" stroke={2} />
      <span style={T(14, 650, "#E6EDF3")}>Metricly</span>
      <span style={{ ...T(12, 500, "#7D8A99"), marginLeft: "auto" }}>Last 30 days ▾</span>
    </div>
    <div style={{ display: "flex", gap: 12, padding: "14px 16px 4px" }}>
      {[
        ["Active users", "12,480", "+6.2%", "#2BD4BD"],
        ["Churn", "3.1%", "−0.4%", "#2BD4BD"],
        ["MRR", "$84.2k", "+11%", "#2BD4BD"],
      ].map(([a, b, c, k]) => (
        <div key={a} style={{ flex: 1, background: "#161D26", borderRadius: 6, padding: "10px 12px", border: "1px solid #1F2731" }}>
          <div style={T(11, 500, "#7D8A99")}>{a}</div>
          <div style={{ display: "flex", alignItems: "baseline", gap: 7, marginTop: 4 }}>
            <span style={T(20, 650, "#E6EDF3")}>{b}</span>
            <span style={T(11, 600, k)}>{c}</span>
          </div>
        </div>
      ))}
    </div>
    <div style={{ padding: "10px 16px" }}>
      <LineChart data={[30, 34, 31, 38, 36, 42, 40, 47, 45, 52, 50, 58, 61]} w={546} h={168} at={chartAt} dur={30} color="#2BD4BD" area="#2BD4BD" width={2.4} />
    </div>
  </Frame>
);

/** "Ideas" — a warm paper notes app with serif headings. */
export const NotesApp: React.FC = () => (
  <Frame w={440} h={380} bg="#FFF9EC" border="#EADFC4" radius={12}>
    <div style={{ height: 40, display: "flex", alignItems: "center", gap: 8, padding: "0 16px", borderBottom: "1px solid #F0E6CC" }}>
      <div style={{ width: 12, height: 12, borderRadius: 3, background: "#FFC94D" }} />
      <span style={T(13, 600, "#6B5A2E")}>Ideas</span>
      <span style={{ ...T(12, 500, "#B09A66"), marginLeft: "auto" }}>Edited 3d ago</span>
    </div>
    <div style={{ padding: "16px 20px", display: "flex", flexDirection: "column", gap: 10 }}>
      <span style={T(26, 500, "#2C2415", FONTS.garamond)}>Launch ideas — Q4</span>
      {[
        "Referral credits for beta teams",
        "Founder story video for launch day",
        "Template gallery: 12 starter workspaces",
        "Partner webinar with design agencies",
        "Rename “Spaces” → “Projects”?",
      ].map((x, i) => (
        <div key={x} style={{ display: "flex", gap: 10, alignItems: "baseline" }}>
          <span style={T(13, 500, "#C2A65C")}>{i + 1}.</span>
          <span style={{ ...T(14, 450, "#3D3420"), whiteSpace: "normal" }}>{x}</span>
        </div>
      ))}
    </div>
    <div style={{ margin: "auto 20px 18px auto", width: 150, padding: 12, background: "#FFE58A", transform: "rotate(-3deg)", boxShadow: "0 6px 14px rgba(120,90,0,0.2)", ...T(12.5, 500, "#5A4300"), whiteSpace: "normal" }}>
      Ask Sam about the launch email timing!
    </div>
  </Frame>
);

/** Team chat with an unread pile-up. */
export const ChatApp: React.FC = () => (
  <Frame w={460} h={330} bg="#1A1D21" border="#2A2E33" radius={10}>
    <div style={{ height: 42, display: "flex", alignItems: "center", gap: 8, padding: "0 14px", borderBottom: "1px solid #2A2E33" }}>
      <Icon name="hash" size={16} color="#9AA0A6" />
      <span style={T(14, 700, "#E8EAED")}>launch</span>
      <span style={{ ...T(11, 700, "#fff"), marginLeft: "auto", background: "#1E9E64", padding: "2px 8px", borderRadius: 10 }}>47 new</span>
    </div>
    <div style={{ padding: "12px 14px", display: "flex", flexDirection: "column", gap: 12 }}>
      {[
        ["Noah Patel", "is the checkout load test still blocked?"],
        ["Ava Romero", "which doc has the final beta list??"],
        ["Leo Park", "screens are in Figma, link in the other thread"],
        ["Sam Okafor", "can someone re-share the launch date"],
      ].map(([n, m]) => (
        <div key={m} style={{ display: "flex", gap: 10 }}>
          <Avatar name={n} size={28} />
          <div>
            <div style={T(12.5, 700, "#E8EAED")}>{n.split(" ")[0]}</div>
            <div style={{ ...T(13, 400, "#BDC1C6"), whiteSpace: "normal" }}>{m}</div>
          </div>
        </div>
      ))}
    </div>
  </Frame>
);

/** Mail inbox with overflowing unread count. */
export const MailApp: React.FC = () => (
  <Frame w={480} h={300} bg="#FFFFFF" radius={8} border="#E3E3E3">
    <div style={{ height: 42, display: "flex", alignItems: "center", gap: 10, padding: "0 14px", borderBottom: "1px solid #EEE" }}>
      <Icon name="mail" size={17} color="#E8453C" stroke={2} />
      <span style={T(14, 650)}>Inbox</span>
      <span style={{ ...T(12, 700, "#E8453C"), marginLeft: 4 }}>128</span>
    </div>
    {[
      ["Finance", "Invoice #2291 overdue — action needed", "9:41"],
      ["Calendr", "Updated: Beta go/no-go moved to 14:00", "9:12"],
      ["Taskline", "You were assigned 6 new issues", "8:55"],
      ["Metricly", "Weekly report: anomaly detected in churn", "8:30"],
      ["Ava Romero", "Re: Re: Fwd: beta list (final_v3)", "Wed"],
    ].map(([a, b, c], i) => (
      <div key={b} style={{ display: "flex", gap: 12, padding: "10px 14px", borderBottom: "1px solid #F3F3F3", background: i < 3 ? "#FAFBFF" : undefined }}>
        <span style={{ ...T(12.5, i < 3 ? 700 : 500), width: 86, overflow: "hidden" }}>{a}</span>
        <span style={{ ...T(12.5, i < 3 ? 600 : 400, "#333"), flex: 1, overflow: "hidden", textOverflow: "ellipsis" }}>{b}</span>
        <span style={T(11.5, 500, "#999")}>{c}</span>
      </div>
    ))}
  </Frame>
);

/** A system notification toast. */
export const Toast: React.FC<{ app: number; title: string; body: string; w?: number }> = ({ app, title, body, w = 380 }) => (
  <div
    style={{
      width: w,
      padding: "12px 14px",
      borderRadius: 14,
      background: "rgba(38,36,44,0.92)",
      border: "1px solid rgba(255,255,255,0.08)",
      display: "flex",
      gap: 12,
      alignItems: "center",
      boxShadow: "0 18px 40px rgba(0,0,0,0.45)",
    }}
  >
    <ToolIcon i={app} size={36} />
    <div style={{ display: "flex", flexDirection: "column", gap: 2, minWidth: 0 }}>
      <span style={T(13, 650, "#F2F2F4")}>{title}</span>
      <span style={{ ...T(12.5, 450, "#B8B6C0"), overflow: "hidden", textOverflow: "ellipsis" }}>{body}</span>
    </div>
    <span style={{ ...T(11, 500, "#8D8A97"), marginLeft: "auto", alignSelf: "flex-start" }}>now</span>
  </div>
);
