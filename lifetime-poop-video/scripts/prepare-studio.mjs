// Remotion Studio plays public/audio/master.wav. On a fresh checkout (where generated audio is not
// committed) copy it from the committed soundtrack deliverable, so the Studio has sound right away.
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "..");
const master = path.join(ROOT, "public/audio/master.wav");
const soundtrack = path.join(ROOT, "Your_Lifetime_Poop_And_Pee_Soundtrack.wav");
if (!fs.existsSync(master) && fs.existsSync(soundtrack)) {
  fs.mkdirSync(path.dirname(master), { recursive: true });
  fs.copyFileSync(soundtrack, master);
  console.log("copied the soundtrack to public/audio/master.wav for the Studio");
}
