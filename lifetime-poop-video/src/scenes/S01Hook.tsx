// SCENE 1 — The viral hook. Golden-hour hero walk toward a sports car; freeze frame and
// record scratch; a giant cartoon poop slams down behind Bob; he turns in horror; dramatic
// zoom into his face; the title crashes in over a wide reveal.
import React from "react";
import { AbsoluteFill } from "remotion";
import { Stage, Cam, shakeAt } from "../components/three/Stage";
import { Toon, BOB, FACES } from "../components/three/Toon";
import { Poop, SportsCar, Ground, CityBlocks, Tree, Puffs } from "../components/three/props";
import { cues, useT } from "../lib/timeline";
import { clamp, easeInOut, ramp } from "../lib/math";
import { PopText, Flash, SpeedLines } from "../components/overlay";

const C = cues("hook");
const B = C.beat;

export const Hook: React.FC = () => {
  const t = useT();
  const freeze = B("freeze"), land = B("land"), fall = B("fall"), turn = B("turn"), zoom = B("zoom"), title = B("title");
  const tw = Math.min(t, freeze); // the world freezes at the freeze beat
  const bobZ = -7.2 + tw * 0.92;
  const walking = t < freeze;
  // poop drop: free fall, then squash-and-stretch settle
  const fk = clamp((t - fall) / (land - fall));
  const poopY = t < land ? 26 * (1 - fk * fk) : 0;
  const after = t - land;
  const squash = t < land ? 1 + fk * 0.35 : 1 - 0.42 * Math.exp(-after * 7) * Math.cos(after * 22);
  const shake = shakeAt(t, [land], 0.9, 3.2) + shakeAt(t, [title], 0.45, 4);
  // Bob: startle hop at landing, then slow horrified turn toward the poop
  const hop = after > 0 && after < 0.45 ? Math.sin((after / 0.45) * Math.PI) * 0.35 : 0;
  const turnK = easeInOut(clamp((t - turn) / 1.15));
  const face = t < land ? FACES.proud : t < turn ? FACES.shock : { ...FACES.horror, look: [0, 0.1] as [number, number] };
  const tremble = t > turn ? Math.sin(t * 60) * 0.015 : 0;

  let cam: Cam;
  if (t < zoom) {
    const push = ramp(t, freeze, freeze + 0.15) * 4;
    cam = { position: [1.3 - t * 0.05, 1.35, bobZ + 8.6], lookAt: [0.2, 2.0, bobZ - 1.2], fov: 42 - push };
  } else if (t < title - 0.25) {
    const k = easeInOut(clamp((t - zoom) / (title - 0.4 - zoom)));
    cam = { position: [0.35, 2.05, bobZ - 2.7 + k * 0.6], lookAt: [0, 2.05, bobZ], fov: 46 - k * 13 };
  } else {
    const k = clamp((t - title) / 2);
    cam = { position: [-1.4, 0.8, 8.6 + k * 1.4], lookAt: [-0.5, 3.1, -6], fov: 42 };
  }
  const bobRot = (walking ? 0 : 0) + turnK * Math.PI;
  return (
    <AbsoluteFill>
      <Stage
        cam={cam}
        shake={shake}
        sky={{ top: "#4f7fd6", mid: "#ffc98a", bot: "#d9a676" }}
        fog={{ color: "#f4c99a", near: 18, far: 85 }}
        sun={{ position: [-9, 8, -12], target: [0, 0, -3], color: "#ffd8a0", intensity: 3.0, size: 14 }}
        hemi={{ sky: "#bcd4ff", ground: "#8a6a50", intensity: 1.1 }}
        focus={t < zoom ? [0, 1.9, bobZ] : t < title - 0.25 ? [0, 2.1, bobZ] : null}
        bloom={0.12}
      >
        <Ground kind="asphalt" rep={40} />
        {[-4.2, 4.2].map((x) => <mesh key={x} position={[x, 0.08, -10]} receiveShadow castShadow><boxGeometry args={[2.6, 0.16, 80]} /><meshStandardMaterial color="#c9c1b6" roughness={0.9} /></mesh>)}
        {Array.from({ length: 12 }, (_, i) => <mesh key={i} position={[0, 0.011, 6 - i * 5]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.18, 2.2]} /><meshStandardMaterial color="#f2efe6" roughness={0.6} /></mesh>)}
        <CityBlocks z={-48} count={14} spread={90} seed={3} />
        {[-6.5, 6.8].map((x, i) => [0, -9, -18, -27].map((z) => <Tree key={`${x}${z}`} position={[x, 0, z + i * 3]} scale={1.3} color={i ? "#4caf50" : "#66bb6a"} />))}
        <SportsCar position={[3.4, 0, -0.9]} rotation={[0, -2.5, 0]} lights={Math.exp(-Math.abs(t - B("carGlint")) * 4)} />
        <Toon look={BOB("adult")} t={t} seed={2} position={[0, 0, bobZ]} rotation={bobRot + tremble}
          face={face} pose={{ walk: walking ? tw * 0.72 : freeze * 0.72, stride: walking ? 1 : 1 - ramp(t, land, land + 0.3), hop, squash: after > 0 && after < 0.5 ? 1 - Math.sin((after / 0.5) * Math.PI) * 0.12 : 1, head: [0, t > turn ? -0.08 : 0.05, 0], armL: t > land ? [-0.4 - hop, 0.5, 1.2] : undefined, armR: t > land ? [-0.4 - hop, 0.5, 1.2] : [0.2, 0.05, 0.4] }}
        />
        {t > fall - 0.2 ? <Poop position={[-0.9, poopY, -7.0]} scale={4.6} face smile squash={squash} rotation={[0, 0.25, 0]} /> : null}
        {t > fall ? <mesh position={[-0.9, 0.02, -7.0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[2.4 * (0.3 + 0.7 * fk), 32]} /><meshBasicMaterial color="#000" transparent opacity={0.35 * fk} depthWrite={false} /></mesh> : null}
        <Puffs t={t} t0={land} origin={[-0.9, 0.3, -7.0]} count={14} spread={5} rise={1.6} size={2.2} life={1.6} color="#d8c4a8" opacity={0.7} />
      </Stage>
      <PopText t={t} at={0.08} until={freeze} y={300} size={78} color="#fff">HOW MUCH <span style={{ color: "#ffd43b" }}>POOP &amp; PEE</span><br />DO YOU MAKE<br />BEFORE YOU DIE?</PopText>
      <Flash t={t} at={freeze} dur={0.22} peak={0.55} />
      <Flash t={t} at={land} dur={0.3} peak={0.5} color="#fff6e0" />
      <SpeedLines t={t} at={zoom + 0.7} dur={1.4} cy={900} />
      <PopText t={t} at={title} crash y={430} size={92}>YOUR LIFETIME</PopText>
      <PopText t={t} at={title + 0.12} crash y={560} size={138} color="#ffd43b">POOP AND PEE</PopText>
      <PopText t={t} at={title + 0.24} crash y={690} size={104}>PRODUCTION</PopText>
    </AbsoluteFill>
  );
};
