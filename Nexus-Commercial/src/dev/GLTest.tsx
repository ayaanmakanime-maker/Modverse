import { ThreeCanvas } from "@remotion/three";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";

export const GLTest: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#08070C" }}>
      <ThreeCanvas width={width} height={height} camera={{ position: [0, 0, 5], fov: 35 }}>
        <ambientLight intensity={0.3} />
        <directionalLight position={[3, 4, 5]} intensity={2} />
        <mesh rotation={[0.4, f * 0.03, 0]}>
          <torusKnotGeometry args={[1, 0.3, 256, 32]} />
          <meshPhysicalMaterial color="#7638E8" metalness={0.6} roughness={0.25} clearcoat={1} />
        </mesh>
      </ThreeCanvas>
      <div style={{ position: "absolute", left: 80, top: 80, color: "#EEE5FF", fontSize: 80, filter: "blur(6px)", fontFamily: "Manrope" }}>GL test</div>
    </AbsoluteFill>
  );
};
