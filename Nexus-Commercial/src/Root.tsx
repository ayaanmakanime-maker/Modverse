import { Composition } from "remotion";
import { loadFonts } from "./engine/typography/fonts";
import { GLTest } from "./dev/GLTest";
import { BrandBoard } from "./dev/BrandBoard";
import { Symbol3DTest } from "./dev/Symbol3DTest";
import { NexusCommercial, NEXUS_DURATION, NEXUS_REEL_DURATION } from "./projects/nexus/NexusCommercial";
import { Animatic, animaticMetadata, AnimaticProps } from "./engine/scene/Animatic";

loadFonts();

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Nexus" component={NexusCommercial} durationInFrames={NEXUS_DURATION} fps={30} width={1920} height={1080} defaultProps={{}} />
    {/* Instagram Reel: 9:16, reel-presenter voiceover + sound design mix */}
    <Composition id="NexusReel" component={NexusCommercial} durationInFrames={NEXUS_REEL_DURATION} fps={30} width={1080} height={1920} defaultProps={{ variant: "reel" as const }} />
    {/* topic-independent storyboard animatic: any project, driven by input props from the CLI */}
    <Composition id="Animatic" component={Animatic} calculateMetadata={animaticMetadata} durationInFrames={150} fps={30} width={1920} height={1080} defaultProps={{ timeline: null, scenes: [] } as AnimaticProps} />
    <Composition id="GLTest" component={GLTest} durationInFrames={30} fps={30} width={1920} height={1080} />
    <Composition id="Symbol3DTest" component={Symbol3DTest} durationInFrames={60} fps={30} width={1920} height={1080} />
    <Composition id="BrandBoard" component={BrandBoard} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
