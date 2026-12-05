import { Config } from "@remotion/cli/config";

// Studio / CLI defaults. On macOS (Apple Silicon) ANGLE uses the real GPU via Metal;
// in a GPU-less Linux container SwiftShader ("swangle") renders WebGL in software.
Config.setChromiumOpenGlRenderer(process.platform === "darwin" ? "angle" : "swangle");
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(94);
Config.setConcurrency(2);
if (process.env.REMOTION_BROWSER) Config.setBrowserExecutable(process.env.REMOTION_BROWSER);
