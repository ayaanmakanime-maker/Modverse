/**
 * Request bodies read with a hard size limit. Content-Length is checked first (cheap rejection), and the stream is
 * counted as it arrives, so chunked bodies without a length — or with a false one — cannot exceed the limit either.
 */
export class BodyTooLargeError extends Error {
  constructor(public readonly limit: number) {
    super(`Request body larger than ${limit} bytes`);
  }
}

export const JSON_BODY_LIMIT = 2_000_000;

export async function readLimited(req: Request, limit: number): Promise<Uint8Array<ArrayBuffer>> {
  const declared = req.headers.get("content-length");
  if (declared !== null && Number(declared) > limit) throw new BodyTooLargeError(limit);
  if (!req.body) return new Uint8Array(new ArrayBuffer(0));
  const reader = req.body.getReader();
  const chunks: Uint8Array[] = [];
  let total = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    total += value.byteLength;
    if (total > limit) {
      await reader.cancel().catch(() => undefined);
      throw new BodyTooLargeError(limit);
    }
    chunks.push(value);
  }
  const out = new Uint8Array(new ArrayBuffer(total));
  let o = 0;
  for (const c of chunks) { out.set(c, o); o += c.byteLength; }
  return out;
}

export async function readJsonLimited(req: Request, limit = JSON_BODY_LIMIT): Promise<unknown> {
  const bytes = await readLimited(req, limit);
  return JSON.parse(new TextDecoder().decode(bytes));
}

/** multipart/form-data parsed from a size-checked buffer. */
export async function readFormLimited(req: Request, limit: number): Promise<FormData> {
  const bytes = await readLimited(req, limit);
  const type = req.headers.get("content-type") ?? "";
  return new Response(bytes, { headers: { "content-type": type } }).formData();
}
