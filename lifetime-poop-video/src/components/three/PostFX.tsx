// Post-processing with three.js' own EffectComposer, driven from R3F's frame loop:
// render -> depth-of-field (bokeh, focused on the subject) -> bloom -> output (tone map + sRGB).
import React, { useLayoutEffect, useMemo } from "react";
import * as THREE from "three";
import { useFrame, useThree } from "@react-three/fiber";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { BokehPass } from "three/examples/jsm/postprocessing/BokehPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";

export const PostFX: React.FC<{ focus: [number, number, number] | null; aperture?: number; bloom?: number }> = ({ focus, aperture = 0.0006, bloom = 0.35 }) => {
  const { gl, scene, camera, size } = useThree();
  const { composer, bokeh, bloomPass } = useMemo(() => {
    const rt = new THREE.WebGLRenderTarget(size.width, size.height, { type: THREE.HalfFloatType, samples: 0 });
    const c = new EffectComposer(gl, rt);
    c.addPass(new RenderPass(scene, camera));
    const bk = new BokehPass(scene, camera, { focus: 10, aperture, maxblur: 0.008 });
    c.addPass(bk);
    const bl = new UnrealBloomPass(new THREE.Vector2(size.width / 2, size.height / 2), bloom, 0.4, 0.96);
    c.addPass(bl);
    c.addPass(new OutputPass());
    return { composer: c, bokeh: bk, bloomPass: bl };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [gl, scene, camera]);
  useLayoutEffect(() => { composer.setSize(size.width, size.height); }, [composer, size.width, size.height]);
  useFrame(() => {
    bokeh.enabled = !!focus;
    if (focus) {
      const d = camera.position.distanceTo(new THREE.Vector3(...focus));
      (bokeh.uniforms as any).focus.value = d;
      (bokeh.uniforms as any).aperture.value = aperture;
    }
    bloomPass.strength = bloom;
    composer.render();
  }, 1);
  return null;
};
