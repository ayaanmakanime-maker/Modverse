import { Composition } from "remotion";
import { loadFonts } from "./engine/typography/fonts";
import { GLTest } from "./dev/GLTest";
import { BrandBoard } from "./dev/BrandBoard";
import { Symbol3DTest } from "./dev/Symbol3DTest";
import { NexusCommercial, NEXUS_DURATION } from "./projects/nexus/NexusCommercial";

loadFonts();

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Nexus" component={NexusCommercial} durationInFrames={NEXUS_DURATION} fps={30} width={1920} height={1080} defaultProps={{}} />
    <Composition id="GLTest" component={GLTest} durationInFrames={30} fps={30} width={1920} height={1080} />
    <Composition id="Symbol3DTest" component={Symbol3DTest} durationInFrames={60} fps={30} width={1920} height={1080} />
    <Composition id="BrandBoard" component={BrandBoard} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
