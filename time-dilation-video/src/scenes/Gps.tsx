// Scene 6: real-world evidence. GPS satellite clocks, relative to ground clocks:
// +45 us/day (weaker gravity, GR) - 7 us/day (orbital speed, SR) = +38 us/day net.
// Uncorrected, 38 us of light-travel time is ~11 km of range error per day.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CameraRig, Earth, Glow, Lights, NebulaSky, Starfield } from "../components/three/core";
import { Card, COLORS, FadeText, FONT_MONO, FONT_TITLE, Kicker, life, textGlow } from "../components/overlay";
import { cues, useT, W } from "../lib/timeline";
import { makeProjector } from "../lib/projection";
import { clamp, easeInOut, easeOut, lerp, ramp } from "../lib/math";

const C = cues("gps");
const T = {
  gps: C.word("GPS") - 0.2,
  grav: C.word("gravitational"),
  vel: C.word("velocity-based"),
  net: C.word("dilation.", 1) + 0.2,
  without: C.word("Without") - 0.2,
  phone: C.word("GPS", 1) - 0.3,
  errors: C.word("errors."),
  end: C.duration,
};

const R_ORBIT = 26560 / 6371; // GPS orbit radius in Earth radii
const INC = (55 * Math.PI) / 180;
const SATS = Array.from({ length: 24 }, (_, i) => ({ plane: Math.floor(i / 4), slot: i % 4 }));
const satPos = (s: { plane: number; slot: number }, t: number): THREE.Vector3 => {
  const u = (s.slot * Math.PI) / 2 + s.plane * 0.26 + t * 0.035;
  const p = new THREE.Vector3(Math.cos(u) * R_ORBIT, 0, Math.sin(u) * R_ORBIT);
  p.applyAxisAngle(new THREE.Vector3(1, 0, 0), INC);
  p.applyAxisAngle(new THREE.Vector3(0, 1, 0), (s.plane * Math.PI) / 3 + 0.4);
  return p;
};
const EARTH_Y = 1.15; // shift Earth up in the frame
const RECEIVER = new THREE.Vector3(0.25, 0.62, 0.74).normalize(); // a point on the visible hemisphere

const camAt = (t: number) => {
  const a = 0.15 + 0.012 * t;
  const d = lerp(15.5, 12.5, easeInOut(ramp(t, 0, 6)));
  return { position: [Math.sin(a) * d, EARTH_Y + 2.2, Math.cos(a) * d] as [number, number, number], lookAt: [0, EARTH_Y - 1.6, 0] as [number, number, number], fov: 46 };
};

const OrbitRing: React.FC<{ plane: number; opacity: number }> = ({ plane, opacity }) => {
  const geom = useMemo(() => {
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 160; i++) pts.push(satPos({ plane, slot: 0 }, ((i / 160) * Math.PI * 2 - plane * 0.26) / 0.035));
    return new THREE.BufferGeometry().setFromPoints(pts);
  }, [plane]);
  return (
    <lineLoop geometry={geom}>
      <lineBasicMaterial color="#4fb3ff" transparent opacity={opacity} blending={THREE.AdditiveBlending} depthWrite={false} />
    </lineLoop>
  );
};

const Satellite: React.FC<{ p: THREE.Vector3; hi?: number }> = ({ p, hi = 0 }) => (
  <group position={p} lookAt={undefined}>
    <mesh>
      <boxGeometry args={[0.12, 0.12, 0.16]} />
      <meshStandardMaterial color="#d8c48a" metalness={0.6} roughness={0.4} />
    </mesh>
    {[-1, 1].map((sgn) => (
      <mesh key={sgn} position={[sgn * 0.26, 0, 0]}>
        <boxGeometry args={[0.34, 0.012, 0.12]} />
        <meshStandardMaterial color="#1d3f7a" emissive="#1a4a9a" emissiveIntensity={0.6} metalness={0.3} roughness={0.5} />
      </mesh>
    ))}
    <Glow color={hi > 0 ? "#ffc65c" : "#8fdcff"} scale={0.5 + 0.9 * hi} opacity={0.6 + 0.4 * hi} />
  </group>
);

export const Gps: React.FC = () => {
  const t = useT();
  const cam = camAt(t);
  const project = useMemo(() => makeProjector(cam), [cam.position[0], cam.position[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  const off = new THREE.Vector3(0, EARTH_Y, 0);
  const positions = SATS.map((s) => satPos(s, t).add(off));

  // highlight the satellite that sits best in the upper right when "GPS" is said
  const hiIdx = useMemo(() => {
    // must stay inside the safe area (x 520-880, y 360-820) for its whole on-screen window
    let best = 0, bd = Infinity;
    SATS.forEach((s, i) => {
      let d = 0;
      for (let k = 0; k <= 6; k++) {
        const tt = lerp(T.gps, T.without + 0.3, k / 6);
        const q = makeProjector(camAt(tt))(satPos(s, tt).add(new THREE.Vector3(0, EARTH_Y, 0)));
        const e = makeProjector(camAt(tt))([0, EARTH_Y, 0]);
        d += Math.max(0, 520 - q.x, q.x - 760) + Math.max(0, 380 - q.y, q.y - 820) + (q.visible ? 0 : 1e4);
        d += Math.max(0, 300 - Math.hypot(q.x - e.x, q.y - e.y)) * 3; // keep clear of the Earth disc
        d += 0.02 * Math.hypot(q.x - 720, q.y - 560);
      }
      if (d < bd) { bd = d; best = i; }
    });
    return best;
  }, []);
  const hiS = project(positions[hiIdx]);
  const hiOn = life(t, T.gps, T.without + 0.3, 0.4, 0.4);

  // satellites above the receiver's horizon send signals
  const recW = RECEIVER.clone().multiplyScalar(1.0).add(off);
  const recS = project(recW);
  const visibleSats = positions
    .map((p, i) => ({ i, p, el: p.clone().sub(off).normalize().dot(RECEIVER) }))
    .filter((s) => s.el > 0.35)
    .sort((a, b) => b.el - a.el)
    .slice(0, 4);
  const signalsOn = ramp(t, T.without + 0.4, T.without + 1.0);

  // clock-correction cards
  const cardsOut = 1 - ramp(t, T.without - 0.1, T.without + 0.4);
  const tagOn = ramp(t, T.net + 0.3, T.net + 0.8);

  // phone: uncorrected fix drifting over one simulated day
  const phoneOn = ramp(t, T.phone, T.phone + 0.6);
  const day = easeInOut(clamp((t - T.phone - 0.4) / (T.errors + 0.8 - T.phone - 0.4)));
  const hours = day * 24;
  const errKm = day * 38e-6 * 299792.458;

  return (
    <AbsoluteFill>
      <ThreeCanvas width={1080} height={1920} gl={{ antialias: true }}>
        <CameraRig {...cam} />
        <Lights sun={[6, 3, 4]} />
        <NebulaSky seed={7} rotation={[0.2, 1.7, 0]} opacity={0.7} />
        <Starfield t={t} count={5000} seed={61} />
        <Earth radius={1} position={[0, EARTH_Y, 0]} spin={1.9 + t * 0.05} t={t} sun={[0.55, 0.45, 1]} tilt={0.2} />
        {Array.from({ length: 6 }, (_, i) => (
          <OrbitRing key={i} plane={i} opacity={0.22} />
        ))}
        <group position={[0, EARTH_Y, 0]}>
          {/* orbit rings were built around the origin */}
        </group>
        {positions.map((p, i) => (
          <Satellite key={i} p={p} hi={i === hiIdx ? hiOn : 0} />
        ))}
        <Glow position={[recW.x, recW.y, recW.z]} color={COLORS.cyan} scale={0.35 + 0.15 * Math.sin(t * 6)} opacity={signalsOn} />
      </ThreeCanvas>

      <Kicker text="REAL-WORLD EVIDENCE" y={262} opacity={life(t, 0.2, 99, 0.6)} color={COLORS.cyan} />

      {/* highlighted satellite label */}
      <div style={{ position: "absolute", left: Math.min(hiS.x + 30, 700), top: hiS.y - 120, width: 300, opacity: hiOn, fontFamily: FONT_MONO, color: "#fff" }}>
        <div style={{ fontFamily: FONT_TITLE, fontWeight: 700, fontSize: 26, letterSpacing: "0.14em", color: COLORS.gold, textShadow: textGlow(COLORS.gold, 0.4) }}>GPS SATELLITE</div>
        <div style={{ fontSize: 22, opacity: 0.85, marginTop: 4 }}>altitude 20,200 km</div>
        <div style={{ fontSize: 22, opacity: 0.85 }}>speed ≈ 3.9 km/s</div>
      </div>

      {/* clock corrections */}
      <Card x={90} y={985} width={430} opacity={ramp(t, T.grav - 0.1, T.grav + 0.4) * cardsOut} accent={COLORS.gold}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 44, color: COLORS.gold, textShadow: textGlow(COLORS.gold, 0.4), paddingLeft: 10 }}>+45 µs/day</div>
        <div style={{ fontSize: 25, paddingLeft: 10, marginTop: 4 }}>weaker gravity · <b>general</b> rel.</div>
      </Card>
      <Card x={560} y={985} width={430} opacity={ramp(t, T.vel - 0.1, T.vel + 0.4) * cardsOut} accent={COLORS.blue}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 44, color: COLORS.cyan, textShadow: textGlow(COLORS.blue, 0.4), paddingLeft: 10 }}>−7 µs/day</div>
        <div style={{ fontSize: 25, paddingLeft: 10, marginTop: 4 }}>orbital speed · <b>special</b> rel.</div>
      </Card>
      <FadeText x={W / 2} y={1145} width={940} opacity={ramp(t, T.net - 0.1, T.net + 0.4) * cardsOut} size={34} color="#fff">
        Net: satellite clocks gain{" "}
        <span style={{ fontFamily: FONT_MONO, fontSize: 46, color: COLORS.gold, textShadow: textGlow(COLORS.gold, 0.6) }}>≈ 38 µs/day</span>
        <br />
        <span style={{ fontSize: 26, color: COLORS.dim }}>relative to clocks on the ground</span>
      </FadeText>

      {/* correction tags beside satellites */}
      {tagOn > 0 &&
        positions
          .map((p, i) => ({ i, p, q: project(p) }))
          .filter((s) => s.q.visible && s.q.x > 90 && s.q.x < 800 && s.q.y > 340 && s.q.y < 900 && s.p.clone().sub(off).z > 0)
          .slice(0, 4)
          .map((s) => {
          const q = s.q;
          return (
            <div key={s.i} style={{ position: "absolute", left: q.x + 18, top: q.y - 16, opacity: tagOn, fontFamily: FONT_MONO, fontSize: 21, color: COLORS.gold, padding: "2px 8px", borderRadius: 8, background: "rgba(20,12,0,0.6)", border: `1px solid ${COLORS.gold}66`, whiteSpace: "nowrap" }}>
              +38 µs/day
            </div>
          );
        })}

      {/* signals from satellites to the receiver */}
      {signalsOn > 0 && (
        <svg width={W} height={1920} style={{ position: "absolute", inset: 0, opacity: signalsOn }}>
          {visibleSats.map((s, k) => {
            const q = project(s.p);
            return (
              <g key={s.i}>
                <line x1={q.x} y1={q.y} x2={recS.x} y2={recS.y} stroke={COLORS.cyan} strokeOpacity={0.25} strokeWidth={1.5} />
                {[0, 1, 2].map((j) => {
                  const f = ((t * 0.9 + j / 3 + k * 0.17) % 1 + 1) % 1;
                  return <circle key={j} cx={lerp(q.x, recS.x, f)} cy={lerp(q.y, recS.y, f)} r={5} fill="#fff" style={{ filter: `drop-shadow(0 0 6px ${COLORS.cyan})` }} opacity={Math.sin(f * Math.PI)} />;
                })}
              </g>
            );
          })}
          <line x1={recS.x} y1={recS.y} x2={720} y2={985} stroke={COLORS.cyan} strokeOpacity={0.35 * phoneOn} strokeWidth={1.5} strokeDasharray="4 6" />
        </svg>
      )}

      {/* phone with an uncorrected position fix */}
      {phoneOn > 0 && (
        <div style={{ position: "absolute", left: 620, top: 960, width: 300, height: 330, opacity: phoneOn, transform: `translateY(${(1 - easeOut(phoneOn)) * 40}px)` }}>
          <div style={{ position: "absolute", inset: 0, borderRadius: 34, background: "#05080f", border: "3px solid #9fb0c6", boxShadow: `0 0 30px ${COLORS.blue}55` }} />
          <div style={{ position: "absolute", left: 14, top: 14, right: 14, bottom: 14, borderRadius: 24, overflow: "hidden", background: "linear-gradient(160deg,#0b1a2e,#08111f)" }}>
            <svg width={272} height={302}>
              {[30, 80, 140, 200, 250].map((y, i) => (
                <path key={i} d={`M0,${y} C90,${y + 18 * Math.sin(i)} 180,${y - 20} 272,${y + 8}`} stroke="#25405f" strokeWidth={i % 2 ? 7 : 3} fill="none" />
              ))}
              {[50, 130, 210].map((x, i) => (
                <path key={i} d={`M${x},0 C${x + 20},100 ${x - 15},200 ${x + 10},302`} stroke="#25405f" strokeWidth={i === 1 ? 8 : 3} fill="none" />
              ))}
              <circle cx={110} cy={160} r={14} fill={COLORS.blue} stroke="#fff" strokeWidth={3} />
              <circle cx={110} cy={160} r={30} fill={COLORS.blue} opacity={0.2} />
              <line x1={110} y1={160} x2={110 + errKm * 12} y2={160 - errKm * 6} stroke={COLORS.red} strokeWidth={2} strokeDasharray="5 5" />
              <circle cx={110 + errKm * 12} cy={160 - errKm * 6} r={11} fill={COLORS.red} opacity={0.9} />
            </svg>
          </div>
          <div style={{ position: "absolute", left: 30, top: 26, fontFamily: FONT_TITLE, fontWeight: 700, fontSize: 17, letterSpacing: "0.12em", color: COLORS.white, opacity: 0.85 }}>GPS FIX</div>
        </div>
      )}
      {phoneOn > 0 && (
        <div style={{ position: "absolute", left: 90, top: 990, width: 500, opacity: phoneOn, fontFamily: FONT_MONO, color: "#fff" }}>
          <div style={{ fontFamily: FONT_TITLE, fontWeight: 600, fontSize: 23, letterSpacing: "0.14em", color: COLORS.red }}>WITHOUT RELATIVITY</div>
          <div style={{ fontSize: 28, color: COLORS.dim, marginTop: 14 }}>time since sync</div>
          <div style={{ fontSize: 48 }}>{hours.toFixed(1)} h</div>
          <div style={{ fontSize: 28, color: COLORS.dim, marginTop: 10 }}>range error</div>
          <div style={{ fontSize: 48, color: COLORS.red, textShadow: textGlow(COLORS.red, 0.4) }}>{errKm.toFixed(1)} km</div>
          <div style={{ fontFamily: "'Inter Variable'", fontSize: 23, color: COLORS.dim, marginTop: 10 }}>38 µs × c ≈ 11 km per day</div>
        </div>
      )}
    </AbsoluteFill>
  );
};
