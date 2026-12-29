/** Design sheets: turnarounds, expression library, props. usage: tsx src/render/sheets.ts <name,name|all> [scale] */
import { SHEETS } from "./sheetlist";
const name = process.argv[2], scale = Number(process.argv[3] ?? 0.6);
for (const n of name === "all" ? Object.keys(SHEETS) : name.split(",")) SHEETS[n](scale);
