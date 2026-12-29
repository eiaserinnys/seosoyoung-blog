import { readFile, writeFile } from "node:fs/promises";
import { parseArgs } from "node:util";
import { normalize, remote } from "../static/me/js/data.js";
const { values } = parseArgs({ options: { source: { type: "string" }, "allow-fallback": { type: "boolean" } } });
const dest = new URL("../static/me/data/graph.json", import.meta.url);
let data;
try {
  if (values.source) data = await readFile(values.source);
  else {
    const r = await fetch(remote, { signal: AbortSignal.timeout(15000) });
    if (!r.ok) throw Error(r.status);
    data = await r.text();
  }
  normalize(JSON.parse(data));
} catch (error) {
  if (values.source || !values["allow-fallback"]) throw error;
  normalize(JSON.parse(await readFile(dest)));
  console.warn("기존 스냅샷 유지", error.message);
  data = null;
}
if (data) await writeFile(dest, data);
