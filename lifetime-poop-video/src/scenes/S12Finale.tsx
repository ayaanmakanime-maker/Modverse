// SCENE 12 — The finale. Sunset over the mountains: Bob's lifetime poop mountain rises on one
// side, the 40,880 L tank fills on the other, a golden toilet monument emerges between them
// with god rays and a choir, old Bob salutes, fireworks, a single tear. End card, then the
// whole world is flushed away.
import React from "react";
import { AbsoluteFill } from "remotion";
import { Stage, Cam, camPath } from "../components/three/Stage";
import { Toon, BOB, FACES, mat } from "../components/three/Toon";
import { Mountains, PoopPile, Tank, Toilet, Sign, Fireworks, Confetti, Puffs, Tree } from "../components/three/props";
import { cues, useT } from "../lib/timeline";
import { clamp, easeInOut, easeOutBack } from "../lib/math";
import { PopText, Stamp, Y, Footnote, Note } from "../components/overlay";
import { SANS } from "../lib/fonts";

const C = cues("finale");
const B = C.beat;

const Rays: React.FC<{ t: number; on: number }> = ({ t, on }) => (
  <group position={[0, 5.2, -7.5]} rotation={[0, 0, t * 0.15]}>
    {Array.from({ length: 12 }, (_, i) => (
      <mesh key={i} rotation={[0, 0, (i / 12) * Math.PI * 2]} position={[0, 0, 0]}>
        <planeGeometry args={[1.4, 40]} />
        <meshBasicMaterial color="#ffe9a8" transparent opacity={on * (i % 2 ? 0.14 : 0.22)} depthWrite={false} />
      </mesh>
    ))}
  </group>
);

export const Finale: React.FC = () => {
  const t = useT();
  const poopT = B("poop"), peeT = B("pee"), statue = B("statue"), rays = B("rays"), salute = B("salute"), fw = B("fireworks"), tear = B("tear"), sub = B("subscribe"), flush = B("flush");
  const e2 = C.line("e2"), e3 = C.line("e3"), e5 = C.line("e5"), e6 = C.line("e6");
  const pile = easeInOut(clamp((t - poopT) / 1.5));
  const tank = easeInOut(clamp((t - peeT) / 1.8));
  const rise = easeOutBack(clamp((t - statue) / 1.1));
  const rayOn = clamp((t - rays) / 0.6);
  const keys: [number, Cam][] = [
    [0, { position: [0, 6.5, 33], lookAt: [0, 5.5, -10], fov: 50 }],
    [statue - 0.1, { position: [0, 6, 29], lookAt: [0, 5.2, -10], fov: 50 }],
    [statue + 0.5, { position: [0, 4.2, 19], lookAt: [0, 4.4, -6], fov: 46 }],
    [rays, { position: [0, 4.0, 17], lookAt: [0, 4.2, -6], fov: 46 }],
    [salute, { position: [1.0, 2.6, 7.5], lookAt: [0.8, 2.6, -4], fov: 46 }],
    [tear - 0.1, { position: [1.0, 2.5, 6.8], lookAt: [0.8, 2.4, -4], fov: 46 }],
    [tear + 0.15, { position: [2.3, 1.95, 2.2], lookAt: [1.9, 1.8, -2.4], fov: 36 }],
    [e6.start - 0.3, { position: [2.3, 1.95, 1.9], lookAt: [1.9, 1.8, -2.4], fov: 36 }],
    [e6.start + 1.4, { position: [0, 9, 34], lookAt: [0, 11, -20], fov: 54 }],
    [C.duration, { position: [0, 10, 37], lookAt: [0, 12, -20], fov: 54 }],
  ];
  let cam = camPath(t, keys);
  if (t >= tear - 0.1 && t < tear + 0.15) cam = keys[6][1];
  const bursts = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => ({ t0: fw + i * 0.55 + (i > 4 ? 1.6 : 0), p: [[-12, 24, -30], [9, 28, -34], [16, 21, -26], [-5, 31, -40], [2, 22, -24], [-16, 27, -36], [12, 32, -42], [-2, 26, -30], [7, 20, -22], [-9, 22, -26]][i] as [number, number, number], color: ["#ff5252", "#ffd43b", "#69f0ae", "#40c4ff", "#e040fb"][i % 5] }));
  const oldTalk = C.mouth("oldbob", t);
  // the final flush: everything spins down the drain
  const fk = clamp((t - flush) / 1.3);
  const fe = fk * fk * (3 - 2 * fk);
  return (
    <AbsoluteFill style={{ background: "#0d2a4a" }}>
      {fk > 0 ? <div style={{ position: "absolute", inset: 0, background: "repeating-conic-gradient(from 0deg at 50% 50%, #1565c0 0deg 14deg, #4fc3f7 14deg 28deg)", transform: `rotate(${-fe * 540}deg) scale(1.6)` }} /> : null}
      <AbsoluteFill style={{ transform: `rotate(${fe * 900}deg) scale(${1 - fe})`, borderRadius: `${fe * 50}%`, overflow: "hidden" }}>
        <Stage cam={cam} sky={{ top: "#283b6e", mid: "#ff9e5e", bot: "#ffd59e" }} fog={{ color: "#ffc68a", near: 60, far: 220 }}
          sun={{ position: [-14, 10, 6], target: [0, 0, -8], intensity: 2.6, size: 22, color: "#ffd3a0" }} hemi={{ sky: "#ffd9b0", ground: "#5a4a60", intensity: 1.0 }} ambient={0.25}
          focus={t > tear && t < e6.start ? [1.9, 1.8, -2.4] : null} bloom={0.18}>
          <Mountains position={[0, -0.05, 8]} height={70} size={420} seed={3} />
          {/* lifetime poop mountain & the lifetime tank */}
          <PoopPile position={[-5.8, 0, -16.5]} count={1600} radius={6.5} height={9} fill={pile} size={1.1} seed={12} />
          <Tank position={[6.2, 0, -16.5]} level={tank} height={11} radius={4.2} t={t} bubbles={30} />
          {t > poopT + 0.6 ? <Sign lines={["3.74 TONNES"]} w={4.4} h={1.2} bg="#5d4037" fg="#ffd43b" border="#ffd43b" position={[-5.8, Math.max(1, 10.2 * pile), -9.6]} /> : null}
          {t > peeT + 0.6 ? <Sign lines={["40,880 L"]} w={4.0} h={1.2} bg="#f6c52e" fg="#3e2723" border="#3e2723" position={[6.2, 12.2, -12.2]} /> : null}
          {/* the monument */}
          <Rays t={t} on={rayOn} />
          <group position={[0, (rise - 1) * 7, -7]}>
            <mesh material={mat("#d7ccc8", 0.7)} position={[0, 0.9, 0]} scale={[3.6, 1.8, 3.6]} castShadow receiveShadow><boxGeometry /></mesh>
            <mesh material={mat("#bcaaa4", 0.7)} position={[0, 0.25, 0]} scale={[4.6, 0.5, 4.6]} castShadow receiveShadow><boxGeometry /></mesh>
            <Toilet gold position={[0, 1.8, 0.2]} scale={2.6} lid={0.85} />
            <Sign lines={["BOB", "80 YEARS · 0 DAYS OFF"]} w={2.9} h={1.2} bg="#3e2723" fg="#ffd43b" border="#ffd43b" position={[0, 1.0, 1.82]} />
          </group>
          {t > statue && t < statue + 1.5 ? <Puffs t={t} t0={statue} origin={[0, 0.3, -7]} count={14} spread={5} rise={1.4} size={2.6} life={1.3} color="#e8d8c0" opacity={0.85} /> : null}
          <Tree position={[-17, 0, -4]} scale={1.8} color="#2e7d32" />
          <Tree position={[17, 0, -2]} scale={1.6} color="#388e3c" />
          {/* old Bob */}
          {t > statue + 0.5 ? (
            <Toon look={BOB("old")} t={t} seed={121} position={[1.9, 0, -2.4]} rotation={-0.15}
              face={{ ...(t > tear ? { ...FACES.proud, tear: clamp((t - tear) / 1.2), lids: 0.3 } : t > salute ? FACES.proud : FACES.happy), open: oldTalk }}
              pose={{ armR: t > salute && t < e6.start ? [-2.2, -0.25, 2.3] : [0.1, 0.1, 0.3], armL: [0.1, 0.1, 0.3], head: [0, t > salute ? -0.08 : 0, 0] }} />
          ) : null}
          <Fireworks t={t} bursts={bursts} />
          <Confetti t={t} t0={e6.start} origin={[0, 8, -6]} count={220} power={10} seed={9} />
        </Stage>
        <PopText t={t} at={poopT} until={statue - 0.2} y={240} size={78} color="#fff"><Y>3.74</Y> TONNES OF POOP</PopText>
        <PopText t={t} at={peeT} until={statue - 0.2} y={340} size={70} color="#fff"><Y>40,880</Y> LITRES OF PEE</PopText>
        <Stamp t={t} at={C.word("e2", "billionaire")} until={e3.start} y={360} text="UNLIKELY" size={96} rot={-10} />
        <Stamp t={t} at={C.word("e3", "medal")} until={rays} y={360} text="ALSO UNLIKELY" size={84} rot={8} color="#ff9100" />
        <Footnote t={t} at={e6.start} until={sub} y={1240}>Data: Rose et al. (2015), Crit. Rev. Environ. Sci. Technol. 45(17):1827–1879</Footnote>
        {/* end card */}
        {t > sub ? (
          <>
            <div style={{ position: "absolute", inset: 0, background: `rgba(10,18,40,${0.55 * clamp((t - sub) / 0.4)})` }} />
            <PopText t={t} at={sub} y={640} size={120} color="#ff4d4d" crash>SUBSCRIBE</PopText>
            <PopText t={t} at={sub + 0.25} y={800} size={60} color="#fff">FOR MORE INFORMATION<br />YOU NEVER NEEDED.</PopText>
            <Note t={t} at={sub + 0.5} y={1180} size={26} weight={600}>Source: Rose C, Parker A, Jefferson B, Cartmell E (2015).<br />The characterization of feces and urine. Crit Rev Environ Sci Technol 45(17):1827–1879.</Note>
          </>
        ) : null}
        <div style={{ position: "absolute", left: 0, right: 0, top: 120, textAlign: "center", opacity: t > e5.start - 0.2 && t < e5.end + 0.4 ? 1 : 0, fontFamily: SANS, fontWeight: 900, fontSize: 28, color: "#ffe9b0", letterSpacing: "0.25em" }}>BOB · AGE 80</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
