import { Config } from "@remotion/cli/config";

// Software WebGL (SwiftShader via ANGLE) so Three.js renders in a GPU-less container.
Config.setChromiumOpenGlRenderer("swangle");
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);
Config.setConcurrency(4);
if (process.env.REMOTION_BROWSER) Config.setBrowserExecutable(process.env.REMOTION_BROWSER);
