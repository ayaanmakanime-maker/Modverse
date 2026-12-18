/**
 * Silhouette rim: adds a view-dependent (fresnel) rim term to a standard material, violet on the left and warm gold on
 * the lamp side, so the rear-view figure reads as a lit silhouette rather than a grey mannequin.
 */
import * as THREE from "three";

export type RimUniforms = { uRimK: { value: number }; uRimL: { value: THREE.Color }; uRimR: { value: THREE.Color } };

export function withRim(mat: THREE.MeshStandardMaterial, shared: RimUniforms, power = 3.0) {
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, shared);
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWN;").replace("#include <beginnormal_vertex>", "#include <beginnormal_vertex>\nvWN = normalize(mat3(modelMatrix) * objectNormal);");
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vWN; uniform float uRimK; uniform vec3 uRimL; uniform vec3 uRimR;")
      .replace(
        "#include <emissivemap_fragment>",
        `#include <emissivemap_fragment>
        {
          float rim = pow(1.0 - clamp(abs(dot(normalize(vNormal), normalize(vViewPosition))), 0.0, 1.0), ${power.toFixed(1)});
          vec3 rc = mix(uRimL, uRimR, smoothstep(-0.25, 0.55, vWN.x));
          totalEmissiveRadiance += rc * rim * uRimK * (0.6 + 0.4 * smoothstep(-0.4, 0.6, vWN.y));
        }`,
      );
  };
  mat.customProgramCacheKey = () => `rim${power}`;
  return mat;
}
