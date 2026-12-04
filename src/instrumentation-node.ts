import { assertEnvironment } from "./lib/config/env";
import { startEmbeddedWorker } from "./lib/jobs/embedded";

/** Node.js-only start-up: refuse an unsafe production configuration, then start the in-process job worker if wanted. */
export function registerNode() {
  try {
    assertEnvironment();
  } catch (e) {
    console.error((e as Error).message);
    process.exit(1);
  }
  startEmbeddedWorker();
}
