import React, { useMemo } from "react";
import * as THREE from "three";
import { SYMBOL as S } from "./tokens";

/**
 * The Nexus symbol as real geometry: three bevelled extrusions stacked in depth
 * (left pillar → diagonal → right pillar), so the weave is physical, not drawn.
 * Coordinates come from the same SYMBOL spec as the SVG mark. 100 SVG units = `scale` world units.
 */
export type Part3D = { pos?: [number, number, number]; rot?: [number, number, number]; opacity?: number; scale?: number };

function capsuleShape(x1: number, y1: number, x2: number, y2: number, w: number, k: number) {
  // shape centred on its own midpoint so parts rotate about their centre; inset by the bevel so the
  // outer silhouette keeps the 2D mark's proportions
  const len = Math.hypot(x2 - x1, y2 - y1) * k;
  const r = (w / 2) * k * 0.8;
  const s = new THREE.Shape();
  const hl = len / 2;
  s.moveTo(-hl, -r);
  s.lineTo(hl, -r);
  s.absarc(hl, 0, r, -Math.PI / 2, Math.PI / 2, false);
  s.lineTo(-hl, r);
  s.absarc(-hl, 0, r, Math.PI / 2, (3 * Math.PI) / 2, false);
  return { shape: s, angle: -Math.atan2(y2 - y1, x2 - x1), mid: [((x1 + x2) / 2 - 50) * k, -((y1 + y2) / 2 - 50) * k] as [number, number] };
}

const usePart = (x1: number, y1: number, x2: number, y2: number, k: number, depth: number) =>
  useMemo(() => {
    const c = capsuleShape(x1, y1, x2, y2, S.stroke, k);
    const geo = new THREE.ExtrudeGeometry(c.shape, {
      depth,
      bevelEnabled: true,
      bevelThickness: depth * 0.7,
      bevelSize: S.stroke * k * 0.2,
      bevelSegments: 18,
      curveSegments: 48,
    });
    geo.translate(0, 0, -depth / 2);
    geo.computeVertexNormals();
    return { geo, angle: c.angle, mid: c.mid };
  }, [x1, y1, x2, y2, k, depth]);

export const NexusSymbol3D: React.FC<{
  scale?: number;
  parts?: { left?: Part3D; diag?: Part3D; right?: Part3D };
  rotation?: [number, number, number];
  position?: [number, number, number];
  emissive?: number;
}> = ({ scale = 2, parts = {}, rotation = [0, 0, 0], position = [0, 0, 0], emissive = 0 }) => {
  const k = scale / 100;
  const depth = S.stroke * k * 0.42;
  const L = usePart(S.left.x, S.left.y1, S.left.x, S.left.y2, k, depth);
  const D = usePart(S.diag.x1, S.diag.y1, S.diag.x2, S.diag.y2, k, depth);
  const R = usePart(S.right.x, S.right.y1, S.right.x, S.right.y2, k, depth);
  const layer = depth * 1.9;

  const pearl = (o: number) => (
    <meshPhysicalMaterial
      color="#EDE6FC"
      metalness={0.2}
      roughness={0.28}
      clearcoat={1}
      clearcoatRoughness={0.14}
      transparent={o < 1}
      opacity={o}
    />
  );
  const violet = (o: number) => (
    <meshPhysicalMaterial
      color="#7A3BEF"
      metalness={0.35}
      roughness={0.26}
      clearcoat={1}
      clearcoatRoughness={0.06}
      emissive="#4A1CA8"
      emissiveIntensity={0.12 + emissive}
      transparent={o < 1}
      opacity={o}
    />
  );
  const piece = (P: ReturnType<typeof usePart>, z: number, t: Part3D | undefined, mat: (o: number) => React.ReactNode) => {
    const [px, py, pz] = t?.pos ?? [0, 0, 0];
    const [rx, ry, rz] = t?.rot ?? [0, 0, 0];
    const o = t?.opacity ?? 1;
    if (o <= 0.001) return null;
    return (
      <group position={[P.mid[0] + px, P.mid[1] + py, z + pz]} rotation={[rx, ry, rz]} scale={t?.scale ?? 1}>
        <mesh geometry={P.geo} rotation={[0, 0, P.angle]}>
          {mat(o)}
        </mesh>
      </group>
    );
  };
  return (
    <group rotation={rotation} position={position}>
      {piece(L, 0, parts.left, pearl)}
      {piece(D, layer, parts.diag, violet)}
      {piece(R, layer * 2, parts.right, pearl)}
    </group>
  );
};
