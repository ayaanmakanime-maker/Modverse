/**
 * Reverse the latest applied migration with its script in drizzle/down/ (see drizzle/down/README.md).
 * Usage: npm run db:rollback            (asks for --yes in strict modes)
 */
process.env.MODVERSE_AUTO_SEED = "false";
process.env.MODVERSE_AUTO_MIGRATE = "false";
import { readFileSync, existsSync } from "node:fs";
import path from "node:path";
import { sql } from "drizzle-orm";
import { getDbState, closeDb } from "../src/lib/db/client";
import { isStrict } from "../src/lib/config/env";

interface Journal { entries: { idx: number; when: number; tag: string }[] }

(async () => {
  if (isStrict() && !process.argv.includes("--yes")) throw new Error("Production/staging rollback: take a backup, stop the app and worker, then run again with --yes.");
  const journal = JSON.parse(readFileSync(path.resolve("drizzle/meta/_journal.json"), "utf8")) as Journal;
  const { db } = await getDbState();
  const res = await db.execute(sql`select id, created_at from drizzle.__drizzle_migrations order by created_at desc limit 1`);
  const rows = (res as unknown as { rows: { id: number; created_at: string | number }[] }).rows;
  if (!rows.length) throw new Error("No applied migrations.");
  const when = Number(rows[0].created_at);
  const entry = journal.entries.find((e) => e.when === when);
  if (!entry) throw new Error(`The latest applied migration (${when}) is not in this checkout's journal.`);
  const down = path.resolve("drizzle/down", `${entry.tag}.sql`);
  if (!existsSync(down)) throw new Error(`${entry.tag} has no reverse script (drizzle/down/${entry.tag}.sql); restore from a backup instead.`);
  const statements = readFileSync(down, "utf8").split(/;\s*$/m).map((s) => s.replace(/^\s*--.*$/gm, "").trim()).filter(Boolean);
  await db.transaction(async (tx) => {
    for (const st of statements) await tx.execute(sql.raw(st));
    await tx.execute(sql`delete from drizzle.__drizzle_migrations where id = ${rows[0].id}`);
  });
  console.log(`Rolled back ${entry.tag}.`);
  await closeDb();
})().catch(async (e) => {
  console.error((e as Error).message);
  await closeDb().catch(() => undefined);
  process.exit(1);
});
