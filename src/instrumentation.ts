/**
 * Runs once when the server starts. Strict modes (MODVERSE_ENV=staging|production) refuse to start with an unsafe
 * configuration — see src/lib/config/env.ts and docs/PRODUCTION_DEPLOYMENT.md.
 */
export async function register() {
  if (process.env.NEXT_RUNTIME !== "nodejs") return;
  const { assertEnvironment } = await import("./lib/config/env");
  try {
    assertEnvironment();
  } catch (e) {
    console.error((e as Error).message);
    process.exit(1);
  }
}
