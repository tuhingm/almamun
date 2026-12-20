/**
 * OES FRED relay — Cloudflare Worker
 * Lets the OES Data Cleaning Lab fetch FRED series in the browser. FRED does not accept requests
 * straight from web pages, so the Lab asks this Worker, which asks the FRED API and passes the
 * answer back. Nothing is stored or cached (FRED's terms forbid keeping copies).
 *
 * Required secret: FRED_API_KEY (free key from https://fred.stlouisfed.org/docs/api/api_key.html)
 * Optional variable: ALLOWED_ORIGINS (comma-separated sites allowed to call the relay)
 *
 * Endpoints (GET):
 *   /health                                   -> {ok, key}
 *   /search?q=consumer+price&limit=25         -> {results:[{id,title,frequency,units,seasonal_adjustment,start,end,popularity}]}
 *   /series?ids=GDPC1,UNRATE&start=1990&end=2026
 *                                             -> {series:[{id,title,units,frequency,seasonal_adjustment,last_updated,copyright,obs:[[date,value]]}], errors:[...]}
 */
const FRED = "https://api.stlouisfed.org/fred";
const MAX_IDS = 20;
const ID_RE = /^[A-Za-z0-9_.]{1,40}$/;
const NOTICE = "This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis. Terms of use: https://fred.stlouisfed.org/docs/api/terms_of_use.html";

function allowedOrigin(origin, env) {
  const list = String(env.ALLOWED_ORIGINS || "https://tuhingm.github.io").split(",").map(s => s.trim()).filter(Boolean);
  if (!origin) return null;
  if (list.includes(origin)) return origin;
  if (/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin)) return origin;
  return null;
}
function reply(data, status, origin) {
  const h = { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", "Vary": "Origin", "X-FRED-Notice": "uses the FRED API; not endorsed by the Federal Reserve Bank of St. Louis" };
  if (origin) { h["Access-Control-Allow-Origin"] = origin; h["Access-Control-Allow-Methods"] = "GET,OPTIONS"; h["Access-Control-Allow-Headers"] = "Content-Type"; h["Access-Control-Max-Age"] = "86400"; }
  return new Response(JSON.stringify(data), { status: status || 200, headers: h });
}
async function fred(path, params, env) {
  const u = new URL(FRED + path);
  for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== null && v !== "") u.searchParams.set(k, String(v));
  u.searchParams.set("api_key", env.FRED_API_KEY);
  u.searchParams.set("file_type", "json");
  const r = await fetch(u.toString(), { headers: { "Accept": "application/json" }, cf: { cacheTtl: 0, cacheEverything: false } });
  let j = null; try { j = await r.json(); } catch (e) { /* not JSON */ }
  if (!r.ok || !j || j.error_code) {
    const msg = j && j.error_message ? String(j.error_message).replace(/\s+/g, " ").trim() : "FRED answered HTTP " + r.status;
    const err = new Error(msg); err.status = r.status === 429 ? 429 : (r.status >= 400 && r.status < 500 ? 400 : 502); throw err;
  }
  return j;
}
const num = v => { if (v === null || v === undefined || v === "" || v === ".") return null; const n = Number(v); return Number.isFinite(n) ? n : null; };
const year = (v, d) => { const n = parseInt(v, 10); return n >= 1600 && n <= 2200 ? n : d; };

async function seriesOne(id, start, end, env) {
  const [meta, obs] = await Promise.all([
    fred("/series", { series_id: id }, env),
    fred("/series/observations", { series_id: id, observation_start: start + "-01-01", observation_end: end + "-12-31" }, env)
  ]);
  const s = (meta.seriess || [])[0] || {};
  return {
    id: s.id || id, title: s.title || id, units: s.units || "", frequency: s.frequency || "", seasonal_adjustment: s.seasonal_adjustment_short || "",
    last_updated: s.last_updated || "", copyright: /copyright/i.test(String(s.notes || "")),
    obs: (obs.observations || []).map(o => [o.date, num(o.value)])
  };
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url), origin = allowedOrigin(request.headers.get("Origin"), env);
    if (request.method === "OPTIONS") return origin ? new Response(null, { status: 204, headers: { "Access-Control-Allow-Origin": origin, "Access-Control-Allow-Methods": "GET,OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Max-Age": "86400", "Vary": "Origin" } }) : new Response(null, { status: 403 });
    if (request.method !== "GET") return reply({ error: "Only GET is supported." }, 405, origin);
    if (url.pathname === "/health") return reply({ ok: true, key: !!env.FRED_API_KEY, notice: NOTICE }, 200, origin);
    if (!origin) return reply({ error: "This relay only answers the OES website." }, 403, null);
    if (!env.FRED_API_KEY) return reply({ error: "The relay has no FRED API key yet. Add the FRED_API_KEY secret in Cloudflare." }, 500, origin);
    try {
      if (url.pathname === "/search") {
        const q = (url.searchParams.get("q") || "").trim().slice(0, 120);
        if (!q) return reply({ error: "Type a few words to search." }, 400, origin);
        const limit = Math.min(Math.max(parseInt(url.searchParams.get("limit") || "25", 10) || 25, 1), 50);
        const j = await fred("/series/search", { search_text: q, limit, order_by: "popularity", sort_order: "desc" }, env);
        return reply({ notice: NOTICE, results: (j.seriess || []).map(s => ({ id: s.id, title: s.title, frequency: s.frequency_short || s.frequency, units: s.units_short || s.units, seasonal_adjustment: s.seasonal_adjustment_short || "", start: s.observation_start, end: s.observation_end, popularity: s.popularity })) }, 200, origin);
      }
      if (url.pathname === "/series") {
        const ids = [...new Set(String(url.searchParams.get("ids") || "").split(",").map(s => s.trim().toUpperCase()).filter(Boolean))];
        if (!ids.length) return reply({ error: "Give at least one FRED series ID." }, 400, origin);
        if (ids.length > MAX_IDS) return reply({ error: "Ask for at most " + MAX_IDS + " series at a time." }, 400, origin);
        const bad = ids.filter(i => !ID_RE.test(i)); if (bad.length) return reply({ error: "Not a FRED series ID: " + bad.join(", ") }, 400, origin);
        const now = new Date().getUTCFullYear(), start = year(url.searchParams.get("start"), 1900), end = year(url.searchParams.get("end"), now);
        const series = [], errors = [];
        for (const id of ids) { try { series.push(await seriesOne(id, start, end, env)); } catch (e) { if (e.status === 429) throw e; errors.push(id + ": " + e.message); } }
        return reply({ notice: NOTICE, series, errors }, series.length ? 200 : 404, origin);
      }
      return reply({ error: "Unknown path. Use /series or /search." }, 404, origin);
    } catch (e) {
      return reply({ error: e.status === 429 ? "FRED asked to slow down. Wait a minute and try again." : (e.message || "The relay could not reach FRED.") }, e.status || 502, origin);
    }
  }
};
