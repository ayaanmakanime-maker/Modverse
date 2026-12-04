export async function register() {
  // Next compiles this file for the Edge runtime too; keeping the Node-only imports behind this exact check
  // (the pattern Next documents) stops `pg`, `fs` and friends from being bundled there.
  if (process.env.NEXT_RUNTIME === "nodejs") {
    const { registerNode } = await import("./instrumentation-node");
    registerNode();
  }
}
