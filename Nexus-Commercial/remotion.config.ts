import { Config } from "@remotion/cli/config";

// Studio-wide render defaults. Per-project overrides live in projects/<slug>/project.json.
Config.setPublicDir("./assets");
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);
Config.setChromiumOpenGlRenderer("angle");
Config.setConcurrency(4);
Config.setPixelFormat("yuv420p");
Config.setCodec("h264");
if (process.env.REMOTION_BROWSER) Config.setBrowserExecutable(process.env.REMOTION_BROWSER);
