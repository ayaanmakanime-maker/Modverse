import { AbsoluteFill, useCurrentFrame } from "remotion";
import { NightField, Grain } from "../engine/lighting/fields";
import { Stage3D, StudioRig } from "../engine/three/Stage3D";
import { NexusSymbol3D } from "../projects/nexus/brand/NexusSymbol3D";

export const Symbol3DTest: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <NightField intensity={0.8} />
      <Stage3D camera={{ position: [0, 0, 7], fov: 30 }} envIntensity={1.0}>
        <StudioRig keyLight={1.2} rim={2.6} bounce={0.6} localKey={1.4} />
        <NexusSymbol3D scale={2.6} rotation={[0.12, -0.35 + f * 0.01, 0]} />
      </Stage3D>
      <Grain />
    </AbsoluteFill>
  );
};
