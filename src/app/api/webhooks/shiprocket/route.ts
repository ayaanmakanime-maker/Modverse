import { NextResponse, type NextRequest } from "next/server";
import { handleShiprocketWebhook } from "@/lib/services/courier";
import { BodyTooLargeError, readLimited } from "@/lib/api/body";

/** Shiprocket tracking webhook — authenticated with the shared token Shiprocket sends as `x-api-key`. */
export async function POST(req: NextRequest) {
  let body: unknown;
  try {
    body = JSON.parse(new TextDecoder().decode(await readLimited(req, 200_000)));
  } catch (e) {
    if (e instanceof BodyTooLargeError) return NextResponse.json({ error: "too large" }, { status: 413 });
    return NextResponse.json({ error: "invalid json" }, { status: 400 });
  }
  const r = await handleShiprocketWebhook(req.headers.get("x-api-key"), body);
  return NextResponse.json(r.body, { status: r.status });
}
