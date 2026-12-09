import React, { useMemo } from "react";
import { AbsoluteFill, Sequence, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { ease } from "../engine/motion/easing";
import { clamp, keys, lerp, tween } from "../engine/motion/interp";
import { C, F, mark } from "./brand";
import { DofBands, Grain, Hud, Title, Vignette, fadeIO } from "./kit";
import { CamKey, CircuitBoard, GlowTube, Mannequin, Stage, V3, camAt, makeBoard, mat, polyPoint, walkPath } from "./three";

/* ============================ S1a · PCB macro (hook) ============================ */

export const PcbMacro: React.FC<{ variant?: "hook" | "chip" }> = ({ variant = "hook" }) => {
  const f = useCurrentFrame();
  const traces = useMemo(() => makeBoard(variant === "hook" ? 7 : 21, 72), [variant]);
  const pulses: [number, number, number][] = [];
  for (let i = 0; i < 18; i++) {
    const start = (i * 7) % 40 - 10 + (i % 3) * 4;
    const u = clamp((f - start) / 34);
    pulses.push([i * 4 + 1, u, u > 0 && u < 1 ? Math.sin(u * Math.PI) * 1.2 + 0.2 : 0]);
  }
  const glow = variant === "hook" ? tween(f, 10, 50, 0.1, 1, ease.quadInOut) : tween(f, 0, 40, 0.2, 1.2, ease.quadInOut);
  const keysCam: CamKey[] =
    variant === "hook"
      ? [
          { f: 0, pos: [4.6, 1.0, 2.9], at: [2.4, 0, 0.9], fov: 32 },
          { f: 60, pos: [3.7, 0.75, 2.2], at: [1.6, 0.02, 0.6], fov: 32, e: ease.linear },
        ]
      : [
          { f: 0, pos: [-2.2, 1.5, 2.4], at: [0, 0.1, 0], fov: 34 },
          { f: 60, pos: [-1.35, 1.0, 1.5], at: [0, 0.12, 0], fov: 34, e: ease.linear },
        ];
  const cam = camAt(f, keysCam);
  return (
    <AbsoluteFill>
      <Stage cam={{ pos: cam.pos, at: cam.at, fov: cam.fov }} exposure={1.05} env={0.35} fog={[C.void, 3, 9]}>
        <ambientLight intensity={0.35} color={C.violet} />
        <directionalLight position={[-2, 3, 1]} intensity={2.2} color="#E8E2FF" />
        <directionalLight position={[3, 1.2, -2]} intensity={1.6} color={C.neon} />
        <pointLight position={[0, 0.8, 0]} intensity={0.8 + glow * 2.2} distance={4} decay={2} color={C.neon} />
        <CircuitBoard traces={traces} pulses={pulses} dieGlow={glow} />
      </Stage>
      <DofBands top={variant === "hook" ? 640 : 420} bottom={560} blur={14} />
    </AbsoluteFill>
  );
};

/* ===================== S1b + S2 · smart room (continuous) ===================== */

const SENSOR: V3 = [-1.5, 2.62, -1.95];
const CTRL: V3 = [1.12, 1.35, -1.95];
const THERMO: V3 = [1.62, 1.42, -1.96];
const PENDANTS: V3[] = [[-0.35, 2.42, -0.6], [0.95, 2.42, -0.6]];
const WIRE_A: V3[] = [[SENSOR[0], SENSOR[1] + 0.12, -1.985], [SENSOR[0], 2.9, -1.985], [CTRL[0], 2.9, -1.985], [CTRL[0], CTRL[1] + 0.1, -1.985]];
const WIRE_L: V3[] = [[CTRL[0], 2.9, -1.985], [CTRL[0], 2.99, -1.9], [CTRL[0], 2.99, -0.7], [PENDANTS[1][0], 2.99, -0.7], [PENDANTS[0][0], 2.99, -0.7]];
const WIRE_T: V3[] = [[CTRL[0] + 0.12, CTRL[1], -1.985], [THERMO[0] - 0.14, THERMO[1], -1.985]];

/** Thermostat face (canvas), redrawn only when its value changes. */
function useThermoTexture(temp: number, active: number) {
  const key = `${temp}|${Math.round(active * 10)}`;
  return useMemo(() => {
    const c = document.createElement("canvas");
    c.width = c.height = 256;
    const g = c.getContext("2d")!;
    g.fillStyle = "#0C0819";
    g.beginPath();
    g.arc(128, 128, 126, 0, Math.PI * 2);
    g.fill();
    g.lineWidth = 12;
    g.strokeStyle = "rgba(180,76,255,0.25)";
    g.beginPath();
    g.arc(128, 128, 100, Math.PI * 0.75, Math.PI * 2.25);
    g.stroke();
    g.strokeStyle = active > 0.5 ? C.neon : "#6F5FA8";
    g.beginPath();
    g.arc(128, 128, 100, Math.PI * 0.75, Math.PI * (0.75 + 1.5 * ((temp - 16) / 14)));
    g.stroke();
    g.fillStyle = C.white;
    g.font = "600 92px 'Space Grotesk'";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText(`${temp}°`, 136, 124);
    g.font = "500 22px 'JetBrains Mono'";
    g.fillStyle = active > 0.5 ? C.neon : "#8F84B8";
    g.fillText(active > 0.5 ? "COMFORT" : "AUTO", 128, 196);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
}

const Room: React.FC<{ f: number }> = ({ f }) => {
  const lightsOn = tween(f, mark("s2_lights_on") - 2, mark("s2_lights_on") + 10, 0, 1, ease.quadInOut) * (1 - tween(f, mark("s2_lights_off"), mark("s2_lights_off") + 14, 0, 1, ease.quadInOut));
  const detect = fadeIO(f, mark("s2_detect"), mark("s2_detect") + 4, mark("s2_detect") + 26, mark("s2_detect") + 40);
  const sig = tween(f, mark("s2_signal") - 2, mark("s2_signal") + 18, 0, 1, ease.quadInOut);
  const sigL = tween(f, mark("s2_signal") + 16, mark("s2_lights_on") + 2, 0, 1, ease.quadInOut);
  const sigT = tween(f, mark("s2_thermo") - 6, mark("s2_thermo") + 8, 0, 1, ease.quadInOut);
  const wireDim = 1 - tween(f, mark("s2_lights_off"), mark("s2_lights_off") + 14, 0, 0.6);
  const thermoAct = tween(f, mark("s2_thermo"), mark("s2_thermo") + 4, 0, 1) * (1 - tween(f, mark("s2_lights_off"), mark("s2_lights_off") + 6, 0, 1));
  const temp = Math.round(keys(f, [[mark("s2_thermo"), 26], [mark("s2_comfort") + 6, 22, ease.quadInOut]]));
  const thermoTex = useThermoTexture(temp, thermoAct);

  // the person: enters through the lit doorway, pauses, leaves
  const inP = walkPath(f, mark("s2_walk_in"), [[-1.55, 0, -2.7], [-1.55, 0, -1.3], [-0.75, 0, 0.35]], 0.052);
  const outP = walkPath(f, mark("s2_leave"), [[-0.75, 0, 0.35], [-1.55, 0, -1.2], [-1.55, 0, -2.9]], 0.07);
  const leaving = f >= mark("s2_leave");
  const person = leaving ? outP : inP;
  const walkAmt = person.moving ? 1 : tween(f, (leaving ? mark("s2_leave") : mark("s2_walk_in")) + 40, (leaving ? mark("s2_leave") : mark("s2_walk_in")) + 52, 1, 0);
  const lookAround = leaving ? 0 : Math.sin((f - 150) / 22) * tween(f, 150, 170, 0, 0.6);
  const heading = person.done && !leaving ? lerp(person.heading, 0.15, tween(f, mark("s2_walk_in") + 50, mark("s2_walk_in") + 70, 0, 1, ease.quadInOut)) : person.heading;
  const present = !(leaving && person.done);

  const wall = useMemo(() => new THREE.MeshStandardMaterial({ color: "#1B1238", roughness: 0.85 }), []);
  const floor = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#140C2C", roughness: 0.5, metalness: 0.05, clearcoat: 0.25, clearcoatRoughness: 0.5 }), []);
  const ceil = useMemo(() => new THREE.MeshStandardMaterial({ color: "#120A2A", roughness: 0.95 }), []);
  const fabric = useMemo(() => new THREE.MeshStandardMaterial({ color: "#3A2D66", roughness: 0.92 }), []);
  const wood = useMemo(() => new THREE.MeshStandardMaterial({ color: "#2A1E3E", roughness: 0.55 }), []);
  const white = useMemo(mat.white, []);
  const dark = useMemo(mat.dark, []);
  const leaf = useMemo(() => new THREE.MeshStandardMaterial({ color: "#3C2A6E", roughness: 0.7 }), []);
  const panel = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffffff", toneMapped: false }), []);
  panel.color.set(C.white).multiplyScalar(0.12 + lightsOn * 2.4);
  const cove = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffffff", toneMapped: false }), []);
  cove.color.set(C.neon).multiplyScalar(0.05 + lightsOn * 1.6);
  const led = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffffff", toneMapped: false }), []);
  led.color.set(detect > 0.05 ? C.neon : "#3A2E66").multiplyScalar(1 + detect * 3);
  const ctrlLed = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffffff", toneMapped: false }), []);
  const ctrlOn = clamp(sig > 0.95 ? 1 : 0) * (0.6 + 0.4 * Math.sin(f / 3)) * wireDim;
  ctrlLed.color.set(C.neon).multiplyScalar(0.3 + ctrlOn * 3);
  const doorSpill = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffffff", toneMapped: false }), []);
  doorSpill.color.set("#CDBBFF").multiplyScalar(1.6);
  const cone = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(C.neon), transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, toneMapped: false }), []);
  cone.opacity = detect * 0.16;
  const thermoM = useMemo(() => new THREE.MeshBasicMaterial({ toneMapped: false }), []);
  thermoM.map = thermoTex;
  thermoM.needsUpdate = true;
  const sp = polyPoint(WIRE_A, sig);
  const spL = polyPoint(WIRE_L, sigL);

  return (
    <>
      <hemisphereLight args={[C.violet, "#05030C", 0.14 + lightsOn * 1.3]} />
      <pointLight position={[0.3, 2.2, 1.2]} intensity={lightsOn * 7} distance={6} decay={1.5} color="#FFF4EE" />
      <spotLight position={[-1.55, 2.1, -3.2]} target-position={[-0.6, 0, 0.6]} angle={0.55} penumbra={0.7} intensity={40} distance={9} decay={2} color="#CBB8FF" />
      <pointLight position={[SENSOR[0] + 0.3, SENSOR[1] - 0.3, SENSOR[2] + 0.6]} intensity={0.9} distance={1.6} decay={2} color="#E8E2FF" />
      <directionalLight position={[-2, 3, -4]} intensity={0.9} color={C.neon} />
      {PENDANTS.map((p, i) => (
        <spotLight key={i} position={[p[0], p[1] - 0.05, p[2]]} target-position={[p[0], 0, p[2] + 0.3]} angle={1.05} penumbra={0.9} intensity={lightsOn * 38} distance={8} decay={1.6} color="#FFF4EE" />
      ))}
      <pointLight position={[0, 2.8, -1.8]} intensity={lightsOn * 5} distance={5} decay={2} color={C.neon} />
      {/* shell */}
      <mesh material={floor} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0.5]}><planeGeometry args={[4.8, 5.4]} /></mesh>
      {/* back wall with a doorway (x -2.0..-1.1), lit corridor behind it */}
      <mesh material={wall} position={[-2.2, 1.5, -2]}><planeGeometry args={[0.4, 3]} /></mesh>
      <mesh material={wall} position={[0.65, 1.5, -2]}><planeGeometry args={[3.5, 3]} /></mesh>
      <mesh material={wall} position={[-1.55, 2.6, -2]}><planeGeometry args={[0.9, 0.8]} /></mesh>
      <mesh material={doorSpill} position={[-1.55, 1.1, -2.9]}><planeGeometry args={[1.6, 2.4]} /></mesh>
      <mesh material={floor} position={[-1.55, 0.001, -2.45]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.9, 0.9]} /></mesh>
      <mesh material={dark} position={[-1.12, 1.1, -1.62]} rotation={[0, -1.25, 0]}><boxGeometry args={[0.04, 2.2, 0.86]} /></mesh>
      <mesh material={ceil} position={[0, 3, 0.5]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[4.8, 5.4]} /></mesh>
      <mesh material={wall} position={[-2.4, 1.5, 0.5]} rotation={[0, Math.PI / 2, 0]}><planeGeometry args={[5.4, 3]} /></mesh>
      <mesh material={wall} position={[2.4, 1.5, 0.5]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[5.4, 3]} /></mesh>
      {/* cove strip + pendants */}
      <mesh material={cove} position={[0, 2.97, -1.96]}><boxGeometry args={[4.7, 0.03, 0.04]} /></mesh>
      {PENDANTS.map((p, i) => (
        <group key={i} position={p}>
          <mesh material={dark} position={[0, 0.29, 0]}><cylinderGeometry args={[0.006, 0.006, 0.58, 6]} /></mesh>
          <mesh material={dark}><boxGeometry args={[0.95, 0.05, 0.12]} /></mesh>
          <mesh material={panel} position={[0, -0.027, 0]}><boxGeometry args={[0.9, 0.006, 0.09]} /></mesh>
        </group>
      ))}
      {/* sofa, table, rug, plant, art */}
      <mesh position={[0.35, 0.003, -0.6]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[2.6, 1.8]} />
        <meshStandardMaterial color="#2C2250" roughness={1} />
      </mesh>
      <group position={[0.35, 0, -1.55]}>
        <mesh material={fabric} position={[0, 0.24, 0]}><boxGeometry args={[2.0, 0.42, 0.8]} /></mesh>
        <mesh material={fabric} position={[0, 0.62, -0.32]}><boxGeometry args={[2.0, 0.56, 0.18]} /></mesh>
        <mesh material={fabric} position={[-1.0, 0.42, 0]}><boxGeometry args={[0.16, 0.5, 0.8]} /></mesh>
        <mesh material={fabric} position={[1.0, 0.42, 0]}><boxGeometry args={[0.16, 0.5, 0.8]} /></mesh>
      </group>
      <mesh material={wood} position={[0.35, 0.2, -0.45]}><cylinderGeometry args={[0.42, 0.42, 0.04, 40]} /></mesh>
      <mesh material={dark} position={[0.35, 0.1, -0.45]}><cylinderGeometry args={[0.03, 0.03, 0.2, 8]} /></mesh>
      <group position={[2.0, 0, -0.5]}>
        <mesh material={white} position={[0, 0.22, 0]}><cylinderGeometry args={[0.2, 0.16, 0.44, 24]} /></mesh>
        {Array.from({ length: 9 }, (_, i) => (
          <mesh key={i} material={leaf} position={[Math.sin(i * 2.4) * 0.12, 0.75 + (i % 3) * 0.15, Math.cos(i * 2.4) * 0.12]} rotation={[Math.sin(i) * 0.5, i * 0.7, Math.cos(i * 1.3) * 0.5]}>
            <coneGeometry args={[0.09, 0.55, 6]} />
          </mesh>
        ))}
      </group>
      <mesh material={dark} position={[0.35, 1.75, -1.97]}><boxGeometry args={[1.3, 0.8, 0.02]} /></mesh>
      <mesh position={[0.35, 1.75, -1.955]}>
        <planeGeometry args={[1.22, 0.72]} />
        <meshStandardMaterial color="#4A2E8C" roughness={0.6} emissive={C.royal} emissiveIntensity={0.25} />
      </mesh>
      {/* PIR sensor (white Fresnel dome) + detection cone */}
      <group position={SENSOR}>
        <mesh material={white}><boxGeometry args={[0.2, 0.2, 0.05]} /></mesh>
        <mesh material={white} position={[0, 0, 0.03]} scale={[1, 1, 0.75]}>
          <icosahedronGeometry args={[0.075, 4]} />
        </mesh>
        <mesh material={led} position={[0.07, -0.07, 0.03]}><sphereGeometry args={[0.009, 10, 8]} /></mesh>
        <mesh material={cone} position={[0.2, -1.25, 1.0]} rotation={[-0.9, 0, 0.12]}>
          <coneGeometry args={[1.5, 2.8, 32, 1, true]} />
        </mesh>
      </group>
      {/* controller hub */}
      <group position={CTRL}>
        <mesh material={white}><boxGeometry args={[0.24, 0.3, 0.06]} /></mesh>
        <mesh material={ctrlLed} position={[0, 0.08, 0.032]}><boxGeometry args={[0.12, 0.012, 0.004]} /></mesh>
        <mesh material={ctrlLed} position={[0, 0.05, 0.032]}><boxGeometry args={[0.07, 0.012, 0.004]} /></mesh>
      </group>
      {/* thermostat */}
      <group position={THERMO}>
        <mesh material={white} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.15, 0.15, 0.035, 48]} /></mesh>
        <mesh material={thermoM} position={[0, 0, 0.019]}><circleGeometry args={[0.13, 48]} /></mesh>
      </group>
      {/* signal wires */}
      <GlowTube pts={WIRE_A} p={sig} r={0.008} k={1.2 + 0.8 * (1 - wireDim)} />
      <GlowTube pts={WIRE_L} p={sigL} r={0.008} k={1.2} />
      <GlowTube pts={WIRE_T} p={sigT} r={0.008} k={1.2} />
      {sig > 0 && sig < 1 && (
        <group position={sp}>
          <mesh material={led}><sphereGeometry args={[0.035, 12, 10]} /></mesh>
          <pointLight color={C.neon} intensity={3} distance={1.2} decay={2} />
        </group>
      )}
      {sigL > 0 && sigL < 1 && (
        <group position={spL}>
          <mesh material={led}><sphereGeometry args={[0.035, 12, 10]} /></mesh>
          <pointLight color={C.neon} intensity={3} distance={1.2} decay={2} />
        </group>
      )}
      {present && (
        <Mannequin pos={person.pos} heading={heading} phase={person.phase} walk={walkAmt} turn={lookAround} />
      )}
    </>
  );
};

export const SmartRoom: React.FC<{ from: number }> = ({ from }) => {
  const lf = useCurrentFrame();
  const f = lf + from; // absolute frame
  const camKeys: CamKey[] = [
    { f: 52, pos: [SENSOR[0] + 0.25, SENSOR[1] - 0.12, SENSOR[2] + 0.66], at: [SENSOR[0], SENSOR[1] + 0.14, SENSOR[2]], fov: 34 },
    { f: 64, pos: [SENSOR[0] + 0.32, SENSOR[1] - 0.2, SENSOR[2] + 0.98], at: [SENSOR[0], SENSOR[1] + 0.16, SENSOR[2]], fov: 38, e: ease.quadInOut },
    { f: 104, pos: [0.25, 1.55, 4.7], at: [0.05, 1.5, -1.0], fov: 64, e: ease.cinematic },
    { f: mark("s2_thermo") - 8, pos: [0.15, 1.55, 4.35], at: [0.05, 1.5, -1.0], fov: 64, e: ease.linear },
    { f: mark("s2_thermo") + 14, pos: [0.55, 1.5, 0.75], at: [1.5, 1.4, -1.96], fov: 44, e: ease.heavyInOut },
    { f: mark("s2_leave") - 4, pos: [0.65, 1.5, 0.6], at: [1.5, 1.4, -1.96], fov: 44, e: ease.linear },
    { f: mark("s2_leave") + 16, pos: [0.25, 1.55, 4.6], at: [0.05, 1.5, -1.0], fov: 64, e: ease.heavyInOut },
    { f: mark("s2_lights_off") + 18, pos: [0.2, 1.55, 4.2], at: [0.05, 1.5, -1.0], fov: 62, e: ease.linear },
  ];
  const cam = camAt(f, camKeys);
  const lightsOn = tween(f, mark("s2_lights_on") - 2, mark("s2_lights_on") + 10, 0, 1) * (1 - tween(f, mark("s2_lights_off"), mark("s2_lights_off") + 14, 0, 1));
  return (
    <AbsoluteFill>
      <Stage cam={{ pos: cam.pos, at: cam.at, fov: cam.fov }} exposure={0.95 + lightsOn * 0.15} env={0.12 + lightsOn * 0.25}>
        <Room f={f} />
      </Stage>
      {f < 66 && <DofBands top={560} bottom={600} blur={12} />}
    </AbsoluteFill>
  );
};

/* ---------------------------------- overlays ---------------------------------- */

const ChainHud: React.FC = () => {
  const f = useCurrentFrame();
  const steps = [
    { a: "SENSOR", b: "DETECT", at: mark("s2_detect") },
    { a: "CONTROLLER", b: "PROCESS", at: mark("s2_signal") + 14 },
    { a: "ACTION", b: "EXECUTE", at: mark("s2_lights_on") },
  ];
  const vis = fadeIO(f, mark("s2_detect") - 4, mark("s2_detect") + 6, mark("s2_thermo") - 8, mark("s2_thermo") + 4);
  return (
    <div style={{ position: "absolute", top: 410, left: 0, width: "100%", opacity: vis, display: "flex", justifyContent: "center", gap: 18, alignItems: "flex-start" }}>
      {steps.map((s, i) => {
        const on = tween(f, s.at, s.at + 8, 0, 1, ease.quintOut);
        return (
          <React.Fragment key={s.a}>
            {i > 0 && (
              <div style={{ fontFamily: F.mono, fontSize: 30, color: on > 0.5 ? C.neon : "rgba(245,243,255,0.3)", marginTop: 6 }}>→</div>
            )}
            <div style={{ textAlign: "center", minWidth: 150 }}>
              <div style={{ fontFamily: F.mono, fontWeight: 600, fontSize: 28, letterSpacing: "0.12em", color: on > 0.5 ? C.white : "rgba(245,243,255,0.35)" }}>{s.a}</div>
              <div style={{ height: 2, margin: "10px auto", width: 40 + on * 70, background: C.neon, opacity: 0.3 + on * 0.7, boxShadow: on > 0.5 ? `0 0 10px ${C.neon}` : undefined }} />
              <div style={{ fontFamily: F.display, fontWeight: 700, fontSize: 30, letterSpacing: "0.08em", color: on > 0.5 ? C.neon : "rgba(180,76,255,0.3)" }}>{s.b}</div>
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

const AutoOff: React.FC = () => {
  const f = useCurrentFrame();
  const a = mark("s2_leave") + 30, b = mark("s2_lights_off");
  const vis = fadeIO(f, a, a + 6, b + 16, b + 26);
  const p = tween(f, a, b, 0, 1, ease.linear);
  const secs = Math.max(0, Math.ceil(3 * (1 - p)));
  return (
    <div style={{ position: "absolute", top: 430, width: "100%", display: "flex", justifyContent: "center", opacity: vis }}>
      <div style={{ display: "flex", alignItems: "center", gap: 18, padding: "14px 26px", borderRadius: 40, background: "rgba(23,13,69,0.72)", border: "1px solid rgba(180,76,255,0.35)" }}>
        <svg width="40" height="40" viewBox="0 0 40 40">
          <circle cx="20" cy="20" r="16" fill="none" stroke="rgba(180,76,255,0.25)" strokeWidth="4" />
          <circle cx="20" cy="20" r="16" fill="none" stroke={C.neon} strokeWidth="4" strokeDasharray={`${p * 100.5} 200`} transform="rotate(-90 20 20)" />
        </svg>
        <span style={{ fontFamily: F.mono, fontSize: 26, letterSpacing: "0.12em", color: C.white }}>
          {f < b ? `NO PRESENCE · AUTO-OFF ${secs}s` : "LIGHTS OFF · ENERGY SAVED"}
        </span>
      </div>
    </div>
  );
};

const ThermoHud: React.FC = () => {
  const f = useCurrentFrame();
  const vis = fadeIO(f, mark("s2_thermo") + 6, mark("s2_thermo") + 14, mark("s2_leave") - 4, mark("s2_leave") + 4);
  return (
    <div style={{ position: "absolute", top: 420, width: "100%", opacity: vis }}>
      <Hud text="CLIMATE · ADJUSTING TO 22°C" x={0} y={0} at={mark("s2_thermo") + 6} align="center" size={26} />
    </div>
  );
};

export const S1S2: React.FC = () => {
  // absolute timeline; mounted at frame 0 and lasting until S3
  const f = useCurrentFrame();
  const cutToSensor = mark("s1_sensor");
  const s3 = mark("s3_chip") - 40; // not used for layout, S3 begins at its own sequence
  void s3;
  return (
    <AbsoluteFill style={{ background: C.void }}>
      <Sequence durationInFrames={cutToSensor}>
        <PcbMacro variant="hook" />
      </Sequence>
      <Sequence from={cutToSensor}>
        <SmartRoom from={cutToSensor} />
      </Sequence>
      <Title
        lines={[[{ t: "WHAT" }, { t: "IF" }, { t: "TECHNOLOGY" }], [{ t: "COULD" }, { t: "THINK", c: C.neon }, { t: "AHEAD?", c: C.neon }]]}
        at={mark("s1_headline")}
        step={4}
        size={76}
        y={400}
        exitAt={mark("s2_detect") - 16}
      />
      <ChainHud />
      <ThermoHud />
      <AutoOff />
      <Vignette strength={0.5} />
      <Grain opacity={0.05} />
      {/* match-cut flash: processor glow -> sensor LED */}
      <AbsoluteFill style={{ background: C.neon, mixBlendMode: "screen", opacity: f >= cutToSensor - 3 && f < cutToSensor + 5 ? 0.35 * (1 - Math.abs(f - cutToSensor) / 5) : 0 }} />
    </AbsoluteFill>
  );
};
