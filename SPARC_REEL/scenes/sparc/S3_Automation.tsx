import React from "react";
import { AbsoluteFill, Sequence, useCurrentFrame } from "remotion";
import { ease } from "../engine/motion/easing";
import { clamp, tween } from "../engine/motion/interp";
import { C, SCENES, mark } from "./brand";
import { Flash, Grain, Hud, Title, Vignette } from "./kit";
import { PcbMacro } from "./S1S2_Room";
import { CamKey, Stage, camAt } from "./three";
import { FlowCard, FlowFloor, MAIN_FLOW, MORE_FLOWS, ReportPanel, Stamp, Wire, Workflow, cardH, elbow } from "./workflow";

const S = SCENES.S3.from;
const L = (k: string) => mark(k) - S;

/* ------------------------------ workflow space ------------------------------ */

/** Dark studio for the workflow shots: fog for depth, a glossy grid floor, violet rim light. */
const FlowSpace: React.FC<{ cam: CamKey[]; f: number; children: React.ReactNode }> = ({ cam, f, children }) => {
  const c = camAt(f, cam);
  return (
    <Stage cam={{ pos: c.pos, at: c.at, fov: c.fov }} exposure={1.0} env={0.3} fog={[C.void, 5, 19]}>
      <hemisphereLight args={[C.violet, "#05030C", 0.5]} />
      <directionalLight position={[3, 6, 5]} intensity={1.2} color="#F1ECFF" />
      <directionalLight position={[-5, 3, -6]} intensity={2.0} color={C.neon} />
      <FlowFloor />
      {children}
    </Stage>
  );
};

/** Parallel workflows receding into the distance on both sides: "any scale". */
const Crowd: React.FC<{ f: number; speed?: number }> = ({ f, speed = 0.03 }) => (
  <>
    {[-1, 1].flatMap((side) =>
      [0, 1, 2].map((k) => (
        <Workflow key={`${side}${k}`} flow={MORE_FLOWS[(k + (side > 0 ? 1 : 0)) % MORE_FLOWS.length]} f={f + k * 13 + side * 7} built origin={[side * (2.7 + k * 0.5), 0, -2.5 - k * 3.4]} speed={speed} />
      )),
    )}
  </>
);

/** A purchase request checked against rules, approved and passed on. */
const Approval: React.FC<{ f: number; t0: number }> = ({ f, t0 }) => {
  const l = f - t0;
  const w = 1.9;
  const req: [number, number, number] = [0, 2.25, 0];
  const c1: [number, number, number] = [-0.5, 1.35, 0.05];
  const c2: [number, number, number] = [0.5, 0.85, 0.05];
  return (
    <>
      <FlowCard pos={req} w={w} kind="trigger" tag="NEW REQUEST" title="Purchase request" sub="lab equipment · submitted" lit={0.5} />
      <Wire pts={elbow([0, req[1] - cardH(w) / 2, 0], [c1[0], c1[1] + cardH(1.4) / 2, 0])} p={clamp((l + 2) / 5)} f={f} speed={0.05} />
      <FlowCard pos={c1} w={1.4} kind="check" title="Budget check" sub="within limit" p={clamp((l - 1) / 4)} lit={clamp((l - 4) / 4)} done={l > 5} />
      <Wire pts={elbow([c1[0], c1[1] - cardH(1.4) / 2, 0], [c2[0], c2[1] + cardH(1.4) / 2, 0])} p={clamp((l - 4) / 5)} f={f} speed={0.05} />
      <FlowCard pos={c2} w={1.4} kind="check" title="Policy check" sub="rules matched" p={clamp((l - 6) / 4)} lit={clamp((l - 9) / 4)} done={l > 10} />
      <Stamp pos={[0.5, 1.98, 0.12]} p={clamp((l - 11) / 6)} w={1.15} />
    </>
  );
};

/* ---------------------------------- scene ---------------------------------- */

export const S3Automation: React.FC = () => {
  const f = useCurrentFrame();
  const flo = L("s3_flows"), apr = L("s3_approvals"), rep = L("s3_reports") + 8, dat = L("s3_data"), trg = L("s3_trigger");
  const end = SCENES.S3.durationInFrames;
  const flowCam: CamKey[] = [
    { f: flo, pos: [0.3, 3.1, 2.3], at: [0, 3.02, 0], fov: 46 },
    { f: flo + 10, pos: [0.5, 2.6, 3.6], at: [0, 2.3, 0], fov: 48, e: ease.quadInOut },
    { f: apr, pos: [1.1, 1.75, 7.6], at: [0, 1.42, -0.3], fov: 50, e: ease.heavyInOut },
  ];
  const aprCam: CamKey[] = [
    { f: apr, pos: [-0.4, 1.7, 5.8], at: [0, 1.42, 0], fov: 44 },
    { f: rep, pos: [-0.25, 1.62, 5.3], at: [0, 1.42, 0], fov: 44, e: ease.linear },
  ];
  const repCam: CamKey[] = [
    { f: rep, pos: [0.75, 1.3, 4.3], at: [0, 1.13, 0], fov: 42 },
    { f: dat, pos: [0.45, 1.25, 3.95], at: [0, 1.13, 0], fov: 42, e: ease.linear },
  ];
  const heroCam: CamKey[] = [
    { f: dat, pos: [0.9, 1.6, 7.0], at: [0, 1.42, -0.3], fov: 50 },
    { f: end, pos: [2.0, 2.6, 10.2], at: [0, 1.35, -2.2], fov: 50, e: ease.quadInOut },
  ];
  const blur = tween(f, trg - 2, trg + 10, 0, 1, ease.quadInOut);
  const words = [L("s3_trigger"), L("s3_decide"), L("s3_execute")];
  const rp = tween(f, rep, dat + 4, 0, 1, ease.cubicOut);
  return (
    <AbsoluteFill style={{ background: C.void }}>
      <Sequence durationInFrames={flo}>
        <PcbMacro variant="chip" />
        <Hud text="SAME INTELLIGENCE · ANY SCALE" x={0} y={420} at={L("s3_chip")} align="center" size={28} />
      </Sequence>
      <Sequence from={flo} durationInFrames={apr - flo}>
        <FlowSpace cam={flowCam} f={f}>
          <Workflow flow={MAIN_FLOW} f={f} at={flo + 2} stagger={5} />
          <Crowd f={f} />
        </FlowSpace>
        <Hud text="AUTOMATED WORKFLOWS" x={0} y={345} at={4} align="center" size={28} />
      </Sequence>
      <Sequence from={apr} durationInFrames={rep - apr}>
        <FlowSpace cam={aprCam} f={f}>
          <Approval f={f} t0={apr} />
        </FlowSpace>
        <Hud text="SMART APPROVALS" x={0} y={345} at={3} align="center" size={28} />
      </Sequence>
      <Sequence from={rep} durationInFrames={dat - rep}>
        <FlowSpace cam={repCam} f={f}>
          <ReportPanel pos={[0, 1.25, 0]} rot={[0, -0.1, 0]} w={1.7} p={rp} />
          <Wire pts={[[-1.3, 4.6, -0.2], [-1.3, 2.15, -0.2], [-0.45, 2.15, -0.1], [-0.45, 1.8, -0.05]]} p={1} f={f} speed={0.06} packets={3} />
          <Wire pts={[[1.3, 4.6, -0.2], [1.3, 2.25, -0.2], [0.4, 2.25, -0.1], [0.4, 1.8, -0.05]]} p={1} f={f + 9} speed={0.06} packets={3} />
        </FlowSpace>
        <Hud text="REPORTS · DATA PIPELINES" x={0} y={345} at={3} align="center" size={28} />
      </Sequence>
      <Sequence from={dat}>
        <AbsoluteFill style={{ filter: `blur(${blur * 9}px) brightness(${1 - blur * 0.45})`, transform: `scale(${1 + blur * 0.04})` }}>
          <FlowSpace cam={heroCam} f={f}>
            <Workflow flow={MAIN_FLOW} f={f} built speed={0.055} packets={3} doneAll />
            <Crowd f={f} speed={0.055} />
          </FlowSpace>
        </AbsoluteFill>
        <Hud text="DATA IN MOTION" x={0} y={345} at={4} align="center" on={1 - blur} size={28} />
      </Sequence>
      <Title
        lines={[[{ t: "TRIGGER.", c: C.neon }], [{ t: "DECIDE." }], [{ t: "EXECUTE.", c: C.magenta }]]}
        at={words[0]}
        wordAt={words}
        size={132}
        lineHeight={1.0}
        y={600}
        dur={10}
      />
      <Flash at={words[2]} peak={0.28} color={C.magenta} />
      <Vignette strength={0.5} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
