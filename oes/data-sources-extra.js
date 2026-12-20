/* OES Data Sources — DBnomics, Our World in Data, UN SDG, UN Comtrade, FRED, US EIA, Climate Watch, UNCTADstat and market prices (browser-only, no server) */
(function (root) {
  "use strict";
  const esc = v => String(v == null ? "" : v).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const DBN = "https://api.db.nomics.world/v22";
  const OWID = "https://ourworldindata.org/grapher/";
  const SDG = "https://unstats.un.org/sdgapi/v1/sdg";
  const CT = "https://comtradeapi.un.org";
  const FRED = "https://fred.stlouisfed.org";
  const EIA = "https://api.eia.gov/v2/international";
  const CW = "https://www.climatewatchdata.org/api/v1/data/historical_emissions";
  const AV = "https://www.alphavantage.co/query";

  /* ---------- shared helpers ---------- */
  async function getText(url, opts) {
    opts = opts || {};
    const ctl = new AbortController(), to = setTimeout(() => ctl.abort(), opts.ms || 90000);
    try {
      const r = await fetch(url, { mode: "cors", credentials: "omit", signal: ctl.signal, headers: opts.headers || undefined });
      const t = await r.text();
      if (r.status === 404 || r.status === 204) return "";
      if (r.status === 401 || r.status === 403) throw new Error("The provider refused the request (HTTP " + r.status + ")" + (opts.keyHint ? ". " + opts.keyHint : "."));
      if (r.status === 429) throw new Error("The provider asked to slow down (too many requests). Wait a minute and try again.");
      if (!r.ok) throw new Error("The provider answered HTTP " + r.status + ". Narrow the selection and try again.");
      return t;
    } catch (e) {
      if (e.name === "AbortError" || e instanceof TypeError) throw new Error("The request did not complete. The provider may be down or may not allow requests from a web page; you can download the data from its website and upload the file instead.");
      throw e;
    } finally { clearTimeout(to); }
  }
  async function getJSON(url, opts) { const t = await getText(url, opts); if (!t) return null; try { return JSON.parse(t); } catch (e) { throw new Error("The provider sent an answer that is not valid JSON."); } }
  async function cached(key, make) {
    const c = root.OESDataSources && root.OESDataSources.cache;
    if (c) { try { const hit = await c.get(key); if (hit) return hit; } catch (e) { /* cache optional */ } }
    const v = await make();
    if (c) { try { await c.set(key, v); } catch (e) { /* cache optional */ } }
    return v;
  }
  function parseCsv(t) {
    const rows = []; let r = [], f = "", q = false;
    for (let i = 0; i < t.length; i++) {
      const c = t[i];
      if (q) { if (c === '"') { if (t[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
      else if (c === '"') q = true; else if (c === ",") { r.push(f); f = ""; }
      else if (c === "\n") { r.push(f); rows.push(r); r = []; f = ""; } else if (c !== "\r") f += c;
    }
    if (f || r.length) { r.push(f); rows.push(r); }
    return rows;
  }
  const toNum = v => { if (v === null || v === undefined || v === "" || v === "NA") return null; const n = typeof v === "number" ? v : Number(String(v).trim()); return Number.isFinite(n) ? n : null; };
  const yearOf = t => parseInt(String(t).slice(0, 4), 10);
  // records {entity, entity_code, time, series_id, value} -> a wide table when every series shares one time format, otherwise long
  function shape(records, opts) {
    opts = opts || {};
    const fmt = t => /^\d{4}$/.test(String(t)) ? "A" : /Q/.test(String(t)) ? "Q" : /^\d{4}-\d{2}$/.test(String(t)) ? "M" : "D";
    const bySeries = new Map(); for (const r of records) { if (!bySeries.has(r.series_id)) bySeries.set(r.series_id, new Set()); bySeries.get(r.series_id).add(fmt(r.time)); }
    const formats = new Set([...bySeries.values()].flatMap(s => [...s])), ids = [...bySeries.keys()], hasEntity = records.some(r => r.entity_code !== "" && r.entity_code != null);
    if (formats.size > 1) return { headers: [...(hasEntity ? ["entity", "entity_code"] : []), "time", "series_id", "value"], rows: records.map(r => [...(hasEntity ? [r.entity, r.entity_code] : []), r.time, r.series_id, r.value]), layout: "long" };
    const map = new Map();
    for (const r of records) {
      const k = (hasEntity ? r.entity_code : "") + "\u0001" + r.time;
      if (!map.has(k)) map.set(k, { entity: r.entity, entity_code: r.entity_code, time: r.time, v: {} });
      const o = map.get(k); if (o.v[r.series_id] == null) o.v[r.series_id] = r.value;
    }
    const num = t => { const s = String(t); return s; };
    const rows = [...map.values()].sort((a, b) => String(a.entity_code ?? "").localeCompare(String(b.entity_code ?? "")) || num(a.time).localeCompare(num(b.time), undefined, { numeric: true }))
      .map(o => [...(hasEntity ? [o.entity, o.entity_code] : []), /^\d{4}$/.test(String(o.time)) ? +o.time : o.time, ...ids.map(i => o.v[i] == null ? null : o.v[i])]);
    return { headers: [...(hasEntity ? ["entity", "entity_code"] : []), "time", ...ids.map(i => opts.rename && opts.rename[i] || i)], rows, layout: "wide" };
  }
  const csvText = (h, rows) => { const q = v => '"' + String(v == null ? "" : v).replace(/"/g, '""') + '"'; return [h.map(q).join(","), ...rows.map(r => r.map(q).join(","))].join("\r\n"); };
  function save(name, content, type) { const u = URL.createObjectURL(new Blob([content], { type })); const a = document.createElement("a"); a.href = u; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(u), 1000); }

  /* ---------- DBnomics ---------- */
  const dbnomics = {
    name: "DBnomics", site: "https://db.nomics.world/",
    licence: "DBnomics (CEPREMAP) redistributes series from the original providers; each series keeps the licence of its provider.",
    searchDatasets: async q => { const j = await getJSON(DBN + "/search?q=" + encodeURIComponent(q) + "&limit=30"); return ((j && j.results && j.results.docs) || []).map(d => ({ provider: d.provider_code, code: d.code, name: d.name, providerName: d.provider_name, n: d.nb_series })); },
    searchSeries: async (provider, dataset, q) => {
      const j = await getJSON(DBN + "/series/" + encodeURIComponent(provider) + "/" + encodeURIComponent(dataset) + "?observations=0&limit=50" + (q ? "&q=" + encodeURIComponent(q) : ""));
      return { total: j && j.series ? j.series.num_found : 0, items: ((j && j.series && j.series.docs) || []).map(s => ({ id: s.provider_code + "/" + s.dataset_code + "/" + s.series_code, name: s.series_name || s.series_code })) };
    },
    parseIds: text => [...new Set(String(text || "").split(/[\s,;]+/).map(s => s.trim()).filter(s => /^[^/\s]+\/[^/\s]+\/\S+$/.test(s)))],
    async fetch(ids, start, end, onStatus) {
      if (!ids.length) throw new Error("Choose at least one series, or paste series codes in the form PROVIDER/DATASET/SERIES, as shown on db.nomics.world.");
      if (ids.length > 50) throw new Error("Choose at most 50 series at a time.");
      onStatus("Fetching " + ids.length + " series from DBnomics…");
      const url = DBN + "/series?series_ids=" + ids.map(encodeURIComponent).join(",") + "&observations=1&metadata=0&limit=" + ids.length, j = await getJSON(url);
      const docs = (j && j.series && j.series.docs) || [], records = [], warnings = [], series = [];
      for (const d of docs) {
        const id = d.provider_code + "/" + d.dataset_code + "/" + d.series_code; let n = 0;
        series.push({ id, title: d.series_name || id, unit: d.dimensions && (d.dimensions.unit || d.dimensions.UNIT) || "" });
        (d.period || []).forEach((p, i) => { const y = yearOf(p); if (y < start || y > end) return; records.push({ entity: "", entity_code: "", time: p, series_id: id, value: toNum((d.value || [])[i]) }); n++; });
        if (!n) warnings.push(id + ": no observations in " + start + "–" + end + ".");
      }
      const found = new Set(docs.map(d => d.provider_code + "/" + d.dataset_code + "/" + d.series_code)), missing = ids.filter(i => !found.has(i) && !docs.some(d => i.endsWith("/" + d.series_code)));
      if (missing.length) warnings.push("Not found on DBnomics: " + missing.join(", ") + ".");
      return { records, warnings, series, urls: [url] };
    }
  };

  /* ---------- Our World in Data ---------- */
  const owid = {
    name: "Our World in Data", site: "https://ourworldindata.org/",
    licence: "Our World in Data charts are CC BY 4.0; data produced by third parties keep their original licences (see each chart's sources).",
    picks: [
      ["gdp-per-capita-worldbank", "GDP per capita (international-$, 2021 prices)"], ["life-expectancy", "Life expectancy (years)"],
      ["co2-emissions-per-capita", "CO₂ emissions per capita (tonnes per person)"], ["annual-co2-emissions-per-country", "Annual CO₂ emissions (tonnes)"],
      ["primary-energy-cons", "Primary energy use (TWh)"], ["share-of-population-in-extreme-poverty", "Share of population in extreme poverty (%)"],
      ["economic-inequality-gini-index", "Gini coefficient"], ["human-development-index", "Human Development Index"]
    ],
    slugOf: text => { const s = String(text || "").trim(); const m = s.match(/ourworldindata\.org\/grapher\/([a-z0-9-]+)/i); if (m) return m[1].toLowerCase(); return /^[a-z0-9-]+$/i.test(s) ? s.toLowerCase() : null; },
    async fetch(slugs, codes, start, end, countriesOnly, onStatus) {
      if (!slugs.length) throw new Error("Choose a chart, or paste a chart link from ourworldindata.org/grapher/….");
      const records = [], warnings = [], series = [], urls = [], want = new Set(codes.map(c => c.toUpperCase()));
      for (const slug of slugs) {
        onStatus("Fetching " + slug + "…");
        const url = OWID + slug + ".csv?v=1&csvType=full&useColumnShortNames=true", murl = OWID + slug + ".metadata.json?v=1";
        urls.push(url, murl);
        const [text, meta] = await Promise.all([getText(url), getJSON(murl).catch(() => null)]);
        if (!text) { warnings.push(slug + ": no chart with this name."); continue; }
        const rows = parseCsv(text), h = rows[0] || [], ei = h.indexOf("Entity"), ci = h.indexOf("Code"), ti = h.indexOf("Year") >= 0 ? h.indexOf("Year") : h.indexOf("Day");
        if (ei < 0 || ti < 0) throw new Error(slug + ": unexpected file layout from Our World in Data.");
        const valueCols = h.map((c, i) => i).filter(i => i !== ei && i !== ci && i !== ti);
        const cols = meta && meta.columns ? meta.columns : {}, colMeta = name => cols[name] || Object.values(cols).find(c => c.shortName === name) || {};
        for (const i of valueCols) { const m = colMeta(h[i]); series.push({ id: h[i], title: (m.titleShort || m.title || h[i]) + (slugs.length > 1 ? " (" + slug + ")" : ""), unit: m.unit || "" }); }
        let n = 0;
        for (const r of rows.slice(1)) {
          if (r.length < 3 || !r[ti]) continue;
          const code = ci >= 0 ? r[ci] : "", y = yearOf(r[ti]);
          if (y < start || y > end) continue;
          if (countriesOnly && (!code || /^OWID_/.test(code))) continue;
          if (want.size && !want.has(code.toUpperCase())) continue;
          for (const i of valueCols) { records.push({ entity: r[ei], entity_code: code, time: r[ti], series_id: h[i], value: toNum(r[i]) }); n++; }
        }
        if (!n) warnings.push(slug + ": no observations for this selection.");
      }
      return { records, warnings, series, urls };
    }
  };

  /* ---------- UN SDG Global Database ---------- */
  const TOTALS = /^(BOTHSEX|ALLAGE|ALLAREA|_T|_Z|TOTAL|ALL|G)$/i;
  const unsdg = {
    name: "UN SDG Global Database", site: "https://unstats.un.org/sdgs/dataportal",
    licence: "United Nations Statistics Division, Global SDG Indicators Database. Cite the UN and the original data source given for each series.",
    listSeries: () => cached("unsdg-series-v1", async () => ((await getJSON(SDG + "/Series/List?allreleases=false")) || []).map(s => ({ code: s.code, name: s.description, goal: (s.goal || [])[0], indicator: (s.indicator || [])[0] }))),
    listAreas: () => cached("unsdg-areas-v1", async () => ((await getJSON(SDG + "/GeoArea/List")) || []).map(a => ({ code: String(a.geoAreaCode), name: a.geoAreaName })).sort((a, b) => a.name.localeCompare(b.name))),
    async fetch(codes, areas, start, end, totalsOnly, onStatus) {
      if (!codes.length) throw new Error("Choose at least one SDG series.");
      if (!areas.length) throw new Error("Choose at least one country or area.");
      if (codes.length * areas.length > 60) throw new Error("That is " + codes.length * areas.length + " requests; choose fewer series or countries (at most 60 combinations).");
      const records = [], warnings = [], series = new Map(), urls = []; let dropped = 0, nonNumeric = 0;
      for (const c of codes) for (const a of areas) {
        onStatus("Fetching " + c + " for " + a.name + "…");
        const url = SDG + "/Series/Data?seriesCode=" + encodeURIComponent(c) + "&areaCode=" + encodeURIComponent(a.code) + "&timePeriodStart=" + start + "&timePeriodEnd=" + end + "&pageSize=10000";
        urls.push(url);
        const j = await getJSON(url), data = (j && j.data) || [];
        if (!data.length) { warnings.push(c + ": no data for " + a.name + "."); continue; }
        for (const d of data) {
          const dims = Object.entries(d.dimensions || {}).filter(([k, v]) => v != null && v !== "");
          if (totalsOnly && dims.some(([k, v]) => !TOTALS.test(String(v)) && !(k === "Reporting Type"))) { dropped++; continue; }
          const rt = d.dimensions && d.dimensions["Reporting Type"]; if (totalsOnly && rt && rt !== "G" && data.some(x => x.dimensions && x.dimensions["Reporting Type"] === "G" && x.timePeriodStart === d.timePeriodStart && x.geoAreaCode === d.geoAreaCode)) { dropped++; continue; }
          const extra = totalsOnly ? [] : dims.filter(([k, v]) => !TOTALS.test(String(v)) && k !== "Reporting Type").map(([k, v]) => String(v));
          const id = [d.series || c, ...extra].join("_"), v = toNum(d.value);
          if (v === null && d.value != null && d.value !== "") nonNumeric++;
          if (!series.has(id)) series.set(id, { id, title: (d.seriesDescription || c) + (extra.length ? " (" + extra.join(", ") + ")" : ""), unit: d.attributes && d.attributes.Units || "" });
          records.push({ entity: d.geoAreaName || a.name, entity_code: String(d.geoAreaCode || a.code), time: Math.round(Number(d.timePeriodStart)), series_id: id, value: v });
        }
      }
      if (dropped) warnings.push(dropped + " breakdowns (by sex, age, location or national reporting) were left out; untick \"Totals only\" to keep them.");
      if (nonNumeric) warnings.push(nonNumeric + " values such as \">95\" or \"NaN\" were read as missing.");
      return { records, warnings, series: [...series.values()], urls };
    }
  };

  /* ---------- UN Comtrade ---------- */
  const comtrade = {
    name: "UN Comtrade", site: "https://comtradeplus.un.org/",
    licence: "UN Comtrade database, United Nations Statistics Division. The free preview returns at most 500 records per query; see the UN Comtrade terms of use.",
    listReporters: () => cached("comtrade-reporters-v1", async () => (((await getJSON(CT + "/files/v1/app/reference/Reporters.json")) || {}).results || [])
      .filter(r => !r.isGroup && !r.entryExpiredDate).map(r => ({ code: String(r.reporterCode), name: r.reporterDesc || r.text, iso3: r.reporterCodeIsoAlpha3 || "" })).sort((a, b) => a.name.localeCompare(b.name))),
    async fetch(reporters, partner, flows, cmds, start, end, key, onStatus) {
      if (!reporters.length) throw new Error("Choose at least one reporting country.");
      if (!cmds.length) throw new Error("Enter at least one commodity code, for example TOTAL or 27.");
      if (end - start > 11) throw new Error("Choose at most 12 years per query.");
      const years = []; for (let y = start; y <= end; y++) years.push(y);
      const q = "?reporterCode=" + reporters.map(r => r.code).join(",") + "&period=" + years.join(",") + "&partnerCode=" + encodeURIComponent(partner || "0") + "&flowCode=" + flows.join(",") + "&cmdCode=" + cmds.map(encodeURIComponent).join(",");
      const url = key ? CT + "/data/v1/get/C/A/HS" + q : CT + "/public/v1/preview/C/A/HS" + q;
      onStatus("Fetching trade flows from UN Comtrade…");
      const j = await getJSON(url, key ? { headers: { "Ocp-Apim-Subscription-Key": key }, keyHint: "Check the subscription key, or leave it empty to use the free preview." } : {});
      if (j && j.error) throw new Error("UN Comtrade: " + j.error);
      const data = (j && j.data) || [], names = new Map(reporters.map(r => [r.code, r])), records = [], warnings = [], series = new Map();
      for (const d of data) {
        const flow = d.flowCode === "X" ? "exports" : d.flowCode === "M" ? "imports" : String(d.flowCode).toLowerCase();
        const id = flow + "_" + String(d.cmdCode).toLowerCase() + (String(d.partnerCode) !== "0" ? "_partner" + d.partnerCode : "");
        if (!series.has(id)) series.set(id, { id, title: (flow === "exports" ? "Exports" : flow === "imports" ? "Imports" : flow) + ", HS " + d.cmdCode + (String(d.partnerCode) !== "0" ? ", partner " + d.partnerCode : ", to and from the world"), unit: "US dollars" });
        const r = names.get(String(d.reporterCode));
        records.push({ entity: r ? r.name : String(d.reporterCode), entity_code: r && r.iso3 ? r.iso3 : String(d.reporterCode), time: d.refYear || d.period, series_id: id, value: toNum(d.primaryValue) });
      }
      if (!key && data.length >= 500) warnings.push("The free preview stops at 500 records, so some rows may be missing. Choose fewer countries, years or codes, or add a UN Comtrade subscription key.");
      if (!data.length) warnings.push("UN Comtrade returned no records for this selection.");
      return { records, warnings, series: [...series.values()], urls: [url] };
    }
  };

  /* ---------- helpers for the API-key and file-based sources ---------- */
  const slug = t => String(t || "").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 60) || "value";
  const quarterOf = d => { const m = +String(d).slice(5, 7); return String(d).slice(0, 4) + "Q" + Math.ceil(m / 3); };
  // pick the time label for one series from the dates it has values on: annual, quarterly, monthly or the date itself
  function timeLabeller(dates) {
    const ds = dates.filter(d => /^\d{4}-\d{2}-\d{2}$/.test(d));
    if (ds.length !== dates.length || !ds.length) return d => d;
    const months = new Set(ds.map(d => +d.slice(5, 7))), dayOne = ds.every(d => d.slice(8) === "01");
    if (dayOne && months.size === 1 && months.has(1)) return d => +d.slice(0, 4);
    if (dayOne && [...months].every(m => [1, 4, 7, 10].includes(m)) && months.size > 1) return quarterOf;
    if (dayOne) return d => d.slice(0, 7);
    return d => d;
  }
  async function readFile(file) { return typeof file.text === "function" ? file.text() : new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = rej; r.readAsText(file); }); }

  /* ---------- FRED (St. Louis Fed) ---------- */
  const fred = {
    name: "FRED, Federal Reserve Bank of St. Louis", site: "https://fred.stlouisfed.org/",
    licence: "FRED data are provided by the Federal Reserve Bank of St. Louis; some series are copyrighted by their original sources (see each series page for its notes and terms).",
    picks: [["GDPC1", "US real GDP (quarterly)"], ["CPIAUCSL", "US consumer price index (monthly)"], ["PCEPI", "US PCE price index (monthly)"], ["UNRATE", "US unemployment rate (monthly)"], ["PAYEMS", "US nonfarm payroll employment (monthly)"],
      ["INDPRO", "US industrial production index (monthly)"], ["FEDFUNDS", "Effective federal funds rate (monthly)"], ["DGS10", "10-year Treasury yield (daily)"], ["M2SL", "US M2 money stock (monthly)"], ["DEXKOUS", "Korean won per US dollar (daily)"], ["DCOILWTICO", "WTI crude oil price (daily)"]],
    parseIds: text => [...new Set(String(text || "").split(/[\s,;]+/).map(s => { const m = s.match(/fred\.stlouisfed\.org\/(?:series|graph\/\?id=)\/?([A-Za-z0-9_.]+)/i); return (m ? m[1] : s).trim().toUpperCase(); }).filter(s => /^[A-Z0-9_.]{2,40}$/.test(s)))],
    notice: "This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis.",
    termsUrl: "https://fred.stlouisfed.org/docs/api/terms_of_use.html",
    relayUrl: () => getJSON("data/fred-relay.json?d=" + new Date().toISOString().slice(0, 10)).then(j => { const u = j && String(j.url || "").trim().replace(/\/+$/, ""); return /^https:\/\/[a-z0-9.-]+(\/[\w./-]*)?$/i.test(u || "") ? u : ""; }).catch(() => ""),
    async searchRelay(relay, text) {
      const j = await getJSON(relay + "/search?q=" + encodeURIComponent(text) + "&limit=30", { ms: 30000 });
      if (j && j.error) throw new Error("FRED relay: " + j.error);
      return (j && j.results) || [];
    },
    async fetchRelay(relay, ids, start, end, onStatus) {
      if (!ids.length) throw new Error("Choose at least one series, search for one, or paste FRED series IDs.");
      if (ids.length > 20) throw new Error("Choose at most 20 series at a time.");
      onStatus("Fetching " + ids.length + " series from FRED…");
      const url = relay + "/series?ids=" + ids.map(encodeURIComponent).join(",") + "&start=" + start + "&end=" + end;
      let j;
      try { j = await getJSON(url, { ms: 60000 }); }
      catch (e) { if (/HTTP 404/.test(e.message)) j = { series: [], errors: ["None of these IDs were found on FRED."] }; else throw e; }
      if (j && j.error) throw new Error("FRED relay: " + j.error);
      const records = [], warnings = [...((j && j.errors) || [])], series = [];
      for (const s of (j && j.series) || []) {
        const obs = (s.obs || []).filter(o => o[1] !== null), lab = timeLabeller(obs.map(o => o[0])); let n = 0;
        series.push({ id: s.id, title: s.title + (s.seasonal_adjustment ? " (" + s.seasonal_adjustment + ")" : ""), unit: s.units, frequency: s.frequency, last_updated: s.last_updated, copyright: !!s.copyright });
        for (const [d, v] of obs) { const y = yearOf(d); if (y < start || y > end) continue; records.push({ entity: "", entity_code: "", time: lab(d), series_id: s.id, value: v }); n++; }
        if (!n) warnings.push(s.id + ": no observations in " + start + "–" + end + ".");
        if (s.copyright) warnings.push(s.id + " is copyrighted by its original source. FRED allows personal and educational use; other uses need the owner's permission.");
      }
      return { records, warnings, series, urls: [url] };
    },
    csvUrl: (ids, start, end) => FRED + "/graph/fredgraph.csv?id=" + ids.map(encodeURIComponent).join(",") + "&cosd=" + start + "-01-01&coed=" + end + "-12-31",
    // FRED's own CSV: first column the date (observation_date or DATE), then one column per series; "." or empty = missing
    parseCsvText(text, start, end) {
      const rows = parseCsv(String(text || "").replace(/^\ufeff/, "")).filter(r => r.length > 1 || (r[0] || "").trim());
      const h = (rows[0] || []).map(x => x.trim());
      if (h.length < 2 || !/^(observation_date|date)$/i.test(h[0])) throw new Error("This does not look like a FRED download: the first column should be the date (observation_date). Download the file with the button above, or from a series page with Download → CSV.");
      const records = [], warnings = [], series = [];
      for (let c = 1; c < h.length; c++) {
        const id = h[c].replace(/_(\d{8}|\d{4}-\d{2}-\d{2})$/, ""), obs = rows.slice(1).map(r => [String(r[0] || "").trim(), (r[c] || "").trim()]).filter(([d, v]) => d && v !== "" && v !== ".");
        const lab = timeLabeller(obs.map(o => o[0])); let n = 0;
        series.push({ id, title: id, unit: "" });
        for (const [d, v] of obs) { const y = yearOf(d); if (y < start || y > end) continue; records.push({ entity: "", entity_code: "", time: lab(d), series_id: id, value: toNum(v) }); n++; }
        if (!n) warnings.push(id + ": no observations in " + start + "–" + end + ".");
      }
      return { records, warnings, series, urls: [] };
    },
    async fetch(ids, start, end, onStatus) {
      if (!ids.length) throw new Error("Choose at least one series, or paste FRED series IDs such as GDPC1 or links to their FRED pages.");
      if (ids.length > 30) throw new Error("Choose at most 30 series at a time.");
      onStatus("Asking FRED for " + ids.length + " series…");
      const url = fred.csvUrl(ids, start, end), text = await getText(url, { ms: 30000 });
      const r = fred.parseCsvText(text, start, end); r.urls = [url]; return r;
    }
  };

  /* ---------- US EIA international energy data ---------- */
  const eia = {
    name: "US Energy Information Administration (EIA)", site: "https://www.eia.gov/international/data/world",
    licence: "US EIA data are in the public domain; cite the EIA as the source.",
    keyHint: "Check your EIA API key. A free key comes by email from eia.gov/opendata.",
    facet: async (id, key) => { const j = await getJSON(EIA + "/facet/" + id + "?api_key=" + encodeURIComponent(key), { keyHint: eia.keyHint }); return (((j && j.response && j.response.facets) || []).map(f => ({ id: String(f.id), name: f.name || f.alias || String(f.id) }))).sort((a, b) => a.name.localeCompare(b.name)); },
    async fetch(key, products, activities, countries, units, start, end, onStatus) {
      if (!key) throw new Error("Enter your free EIA API key first.");
      if (!products.length) throw new Error("Choose at least one product, for example total energy or crude oil.");
      if (!countries.length) throw new Error("Choose at least one country.");
      const base = EIA + "/data/?api_key=" + encodeURIComponent(key) + "&frequency=annual&data[]=value&start=" + start + "&end=" + end +
        products.map(p => "&facets[productId][]=" + encodeURIComponent(p)).join("") + activities.map(a => "&facets[activityId][]=" + encodeURIComponent(a)).join("") +
        countries.map(c => "&facets[countryRegionId][]=" + encodeURIComponent(c)).join("") + units.map(u => "&facets[unit][]=" + encodeURIComponent(u)).join("") + "&sort[0][column]=period&sort[0][direction]=asc";
      const records = [], warnings = [], series = new Map(), urls = []; let offset = 0, total = Infinity;
      while (offset < total && offset < 100000) {
        onStatus("Fetching EIA data" + (offset ? " (rows " + offset.toLocaleString() + " onwards)" : "") + "…");
        const url = base + "&offset=" + offset + "&length=5000"; urls.push(url.replace(/api_key=[^&]*/, "api_key=YOUR_KEY"));
        const j = await getJSON(url, { keyHint: eia.keyHint }), resp = j && j.response;
        if (j && j.error) throw new Error("EIA: " + (j.error.message || j.error));
        const data = (resp && resp.data) || []; total = resp && resp.total != null ? +resp.total : data.length;
        for (const d of data) {
          const prod = d.productId ?? d.productid, act = d.activityId ?? d.activityid, unit = d.unit || "", v = toNum(d.value);
          const id = slug((d.productName || "product " + prod) + " " + (d.activityName || "") + " " + unit);
          if (!series.has(id)) series.set(id, { id, title: (d.productName || "Product " + prod) + (d.activityName ? ", " + d.activityName : "") + (d.unitName || unit ? " (" + (d.unitName || unit) + ")" : ""), unit: d.unitName || unit });
          if (v === null && d.value != null && d.value !== "" && !/^(--|NA|\(s\)|W|ie)$/i.test(String(d.value))) warnings.push("Value \"" + d.value + "\" read as missing.");
          records.push({ entity: d.countryRegionName || d.countryRegionId, entity_code: d.countryRegionId || "", time: +String(d.period).slice(0, 4), series_id: id, value: v });
        }
        if (!data.length) break; offset += data.length;
      }
      if (!records.length) warnings.push("EIA returned no data for this selection. Not every product has every activity; try another activity or leave it empty.");
      const uniq = [...new Set(warnings)].slice(0, 5);
      return { records, warnings: uniq, series: [...series.values()], urls: urls.slice(0, 3) };
    }
  };

  /* ---------- Climate Watch (World Resources Institute) ---------- */
  const climatewatch = {
    name: "Climate Watch, World Resources Institute", site: "https://www.climatewatchdata.org/ghg-emissions",
    licence: "Climate Watch historical emissions data are published by the World Resources Institute under CC BY 4.0; cite Climate Watch and the underlying source (for example, Climate Watch, PIK or UNFCCC).",
    meta: () => cached("climatewatch-meta-v1", async () => {
      const [src, gases, sectors] = await Promise.all([getJSON(CW + "/data_sources"), getJSON(CW + "/gases"), getJSON(CW + "/sectors")]);
      const arr = x => Array.isArray(x) ? x : (x && x.data) || [];
      return { sources: arr(src).map(s => ({ id: String(s.id), name: s.display_name || s.name, gas_ids: (s.gas_ids || []).map(String), sector_ids: (s.sector_ids || []).map(String) })),
        gases: arr(gases).map(g => ({ id: String(g.id), name: g.name })), sectors: arr(sectors).map(s => ({ id: String(s.id), name: s.name, parent: s.parent_id == null ? "" : String(s.parent_id), source: String(s.data_source_id) })) };
    }),
    async fetch(sourceId, gasIds, sectorIds, isos, start, end, onStatus) {
      if (!sourceId) throw new Error("Load the lists and choose a data source.");
      if (!gasIds.length) throw new Error("Choose at least one gas.");
      if (!sectorIds.length) throw new Error("Choose at least one sector.");
      let q = CW + "?source_ids[]=" + encodeURIComponent(sourceId) + gasIds.map(g => "&gas_ids[]=" + encodeURIComponent(g)).join("") + sectorIds.map(s => "&sector_ids[]=" + encodeURIComponent(s)).join("") +
        isos.map(i => "&regions[]=" + encodeURIComponent(i)).join("") + "&start_year=" + start + "&end_year=" + end + "&per_page=200";
      const records = [], warnings = [], series = new Map(), urls = [];
      for (let page = 1; page <= 200; page++) {
        onStatus("Fetching emissions from Climate Watch (page " + page + ")…");
        const url = q + "&page=" + page; if (page <= 2) urls.push(url);
        const j = await getJSON(url), data = (j && j.data) || [];
        if (!data.length) break;
        for (const d of data) {
          const id = slug(d.sector + " " + d.gas);
          if (!series.has(id)) series.set(id, { id, title: d.sector + ", " + d.gas + (d.unit ? " (" + d.unit + ")" : ""), unit: d.unit || "" });
          for (const e of d.emissions || []) { if (e.year < start || e.year > end) continue; records.push({ entity: d.country, entity_code: d.iso_code3 || "", time: +e.year, series_id: id, value: toNum(e.value) }); }
        }
      }
      if (!records.length) warnings.push("Climate Watch returned no data. Not every source covers every gas and sector; try All GHG and a total sector.");
      return { records, warnings, series: [...series.values()], urls };
    }
  };

  /* ---------- UNCTADstat ---------- */
  const unctad = {
    name: "UNCTADstat, UN Trade and Development", site: "https://unctadstat.unctad.org/datacentre/",
    licence: "UNCTADstat data are published by UN Trade and Development (UNCTAD) under CC BY 3.0 IGO; cite UNCTADstat and the table used.",
    tables: ["Foreign direct investment: inward and outward flows and stock", "Merchandise trade matrix: exports and imports by partner", "Trade in services by category", "Gross domestic product: total and per capita",
      "Free market commodity prices", "Liner shipping connectivity index", "Productive capacities index", "Exchange rates and inflation", "Creative goods and services trade", "Population"],
    listDatasets: async () => cached("unctad-dbn-v1", async () => { const j = await getJSON(DBN + "/datasets/UNCTAD?limit=200"); return ((j && j.datasets && j.datasets.docs) || []).map(d => ({ provider: "UNCTAD", code: d.code, name: d.name, n: d.nb_series })); }),
    // a CSV exported from the UNCTADstat Data Centre: Year, an economy column (label and/or code), category label columns, and value columns
    parseTable(text, start, end, fileName) {
      const all = parseCsv(String(text || "").replace(/^\ufeff/, "")).filter(r => r.some(x => String(x).trim()));
      const hi = all.findIndex(r => r.some(x => /^(year|period)$/i.test(String(x).trim())));
      if (hi < 0) throw new Error("No Year column found. Export the table from the UNCTADstat Data Centre as CSV, or load the file in the Upload section instead.");
      const h = all[hi].map(x => String(x).trim()), body = all.slice(hi + 1);
      const yi = h.findIndex(x => /^(year|period)$/i.test(x));
      const ni = h.findIndex(x => /^(economy|reporter|country)\s*label$/i.test(x)) >= 0 ? h.findIndex(x => /^(economy|reporter|country)\s*label$/i.test(x)) : h.findIndex(x => /^(economy|reporter|country)$/i.test(x));
      const ci = h.findIndex((x, i) => i !== ni && /^(economy|reporter|country)(\s*code)?$/i.test(x));
      const skip = x => /footnote|missing value|flag|status/i.test(x);
      const isNum = i => { const v = body.map(r => String(r[i] ?? "").trim()).filter(Boolean); return v.length > 0 && v.filter(x => toNum(x.replace(/,/g, "")) !== null).length / v.length >= 0.6; };
      const hasLabel = new Set(h.map(x => x.toLowerCase()));
      const used = new Set([yi, ni, ci].filter(i => i >= 0)); h.forEach((x, i) => { if (hasLabel.has((x + " label").toLowerCase())) used.add(i); });
      const values = h.map((x, i) => i).filter(i => !used.has(i) && !skip(h[i]) && isNum(i));
      const cats = h.map((x, i) => i).filter(i => !used.has(i) && !values.includes(i) && !skip(h[i]) && /label$/i.test(h[i]));
      if (!values.length) throw new Error("No numeric value columns found in " + (fileName || "this file") + ".");
      const records = [], series = new Map(); let n = 0;
      for (const r of body) {
        const yr = String(r[yi] ?? "").trim(); if (!yr) continue; const y = yearOf(yr); if (y < start || y > end) continue;
        for (const vi of values) {
          const id = slug([...cats.map(c => r[c]), h[vi]].join(" ")), raw = String(r[vi] ?? "").trim();
          if (!series.has(id)) series.set(id, { id, title: [...cats.map(c => r[c]), h[vi]].filter(Boolean).join(", "), unit: h[vi] });
          records.push({ entity: ni >= 0 ? r[ni] : "", entity_code: ci >= 0 ? r[ci] : ni >= 0 ? r[ni] : "", time: /^\d{4}$/.test(yr) ? +yr : yr, series_id: id, value: raw === "" ? null : toNum(raw.replace(/,/g, "")) }); n++;
        }
      }
      return { records, warnings: n ? [] : ["No rows in " + start + "–" + end + "."], series: [...series.values()], urls: [] };
    }
  };

  /* ---------- Market prices (Alpha Vantage) ---------- */
  const COMMODITIES = [["WTI", "Crude oil, WTI"], ["BRENT", "Crude oil, Brent"], ["NATURAL_GAS", "Natural gas, Henry Hub"], ["COPPER", "Copper"], ["ALUMINUM", "Aluminium"], ["WHEAT", "Wheat"], ["CORN", "Corn"], ["COTTON", "Cotton"], ["SUGAR", "Sugar"], ["COFFEE", "Coffee"], ["ALL_COMMODITIES", "Global commodity price index"]];
  const markets = {
    name: "Alpha Vantage market data", site: "https://www.alphavantage.co/",
    licence: "Market data from Alpha Vantage under its terms of service; check the terms before redistributing prices. Free keys allow about 25 requests a day.",
    commodities: COMMODITIES,
    keyHint: "Check your Alpha Vantage key. A free key is available at alphavantage.co.",
    async call(params, key) {
      const url = AV + "?" + Object.entries(params).map(([k, v]) => k + "=" + encodeURIComponent(v)).join("&") + "&apikey=" + encodeURIComponent(key);
      const j = await getJSON(url, { keyHint: markets.keyHint });
      if (!j) throw new Error("Alpha Vantage sent an empty answer.");
      const msg = j["Error Message"] || j["Note"] || j["Information"];
      if (msg && Object.keys(j).length <= 2) throw new Error("Alpha Vantage: " + String(msg).slice(0, 240));
      return { j, url: url.replace(/apikey=[^&]*/, "apikey=YOUR_KEY") };
    },
    async search(text, key) { const { j } = await markets.call({ function: "SYMBOL_SEARCH", keywords: text }, key); return (j.bestMatches || []).map(m => ({ symbol: m["1. symbol"], name: m["2. name"], region: m["4. region"], currency: m["8. currency"], type: m["3. type"] })); },
    async fetch(key, kind, items, freq, start, end, onStatus) {
      if (!key) throw new Error("Enter your free Alpha Vantage key first.");
      if (!items.length) throw new Error(kind === "fx" ? "Enter at least one currency pair, for example USD/KRW." : kind === "commodity" ? "Choose at least one commodity." : "Enter at least one symbol, for example SPY or IBM.");
      if (items.length > 5) throw new Error("Choose at most 5 at a time; free keys allow about 25 requests a day.");
      const records = [], warnings = [], series = [], urls = [];
      const label = d => freq === "monthly" ? d.slice(0, 7) : freq === "quarterly" ? quarterOf(d) : freq === "annual" ? +d.slice(0, 4) : d;
      for (const it of items) {
        onStatus("Fetching " + it + " from Alpha Vantage…");
        let params, id, title;
        if (kind === "stock") { params = { function: freq === "daily" ? "TIME_SERIES_DAILY" : freq === "weekly" ? "TIME_SERIES_WEEKLY_ADJUSTED" : "TIME_SERIES_MONTHLY_ADJUSTED", symbol: it }; id = slug(it) + "_close"; title = it + (freq === "daily" ? " closing price" : " adjusted closing price"); }
        else if (kind === "fx") { const [a, b] = it.split("/"); params = { function: freq === "daily" ? "FX_DAILY" : freq === "weekly" ? "FX_WEEKLY" : "FX_MONTHLY", from_symbol: a, to_symbol: b }; id = slug(a + b); title = b + " per " + a; }
        else { params = { function: it, interval: freq }; id = slug(it); title = (COMMODITIES.find(c => c[0] === it) || [it, it])[1]; }
        const { j, url } = await markets.call(params, key); urls.push(url);
        let n = 0;
        if (kind === "commodity") {
          for (const o of j.data || []) { const y = yearOf(o.date); if (y < start || y > end) continue; records.push({ entity: "", entity_code: "", time: label(o.date), series_id: id, value: o.value === "." ? null : toNum(o.value) }); n++; }
          series.push({ id, title: (j.name || title) + (j.unit ? " (" + j.unit + ")" : ""), unit: j.unit || "" });
        } else {
          const tsKey = Object.keys(j).find(k => /time series/i.test(k)), ts = tsKey ? j[tsKey] : null;
          if (!ts) throw new Error("Alpha Vantage returned no prices for " + it + ". Check the symbol with the search box.");
          for (const [d, o] of Object.entries(ts)) {
            const y = yearOf(d); if (y < start || y > end) continue;
            const k = Object.keys(o).find(x => /adjusted close/i.test(x)) || Object.keys(o).find(x => /close/i.test(x));
            records.push({ entity: "", entity_code: "", time: label(d), series_id: id, value: toNum(o[k]) }); n++;
          }
          series.push({ id, title, unit: kind === "fx" ? b_of(it) : "" });
          if (freq === "daily") warnings.push("Free keys return only about the last 100 trading days of daily prices; use weekly or monthly for long histories.");
        }
        if (!n) warnings.push(it + ": no observations in " + start + "–" + end + ".");
      }
      records.sort((a, b) => String(a.time).localeCompare(String(b.time)));
      return { records, warnings: [...new Set(warnings)], series, urls };
    }
  };
  const b_of = it => (String(it).split("/")[1] || "") + " per " + (String(it).split("/")[0] || "");


  /* ---------- US macro: nightly copy from BLS, New York Fed and Treasury, kept on this website ---------- */
  const usmacro = {
    name: "US macro (BLS, New York Fed, US Treasury)", site: "https://www.bls.gov/data/",
    licence: "Copied nightly from the publishing agencies: US Bureau of Labor Statistics, Federal Reserve Bank of New York reference rates and US Treasury par yields. Daily rates and yields are monthly averages computed by OES. Cite the agency shown for each series.",
    url: "data/us-macro.json",
    load: () => getJSON(usmacro.url + "?d=" + new Date().toISOString().slice(0, 10)).then(j => { if (!j || !Array.isArray(j.series)) throw new Error("The US macro copy is not on the website yet. It is made by a nightly job, so try again after 07:45 Korea time."); return j; }),
    fetch(doc, ids, start, end) {
      if (!ids.length) throw new Error("Tick at least one series.");
      const records = [], warnings = [], series = [];
      for (const s of doc.series.filter(x => ids.includes(x.id))) {
        let n = 0;
        series.push({ id: s.id, title: s.title + " (" + s.source + ")", unit: s.unit, source: s.source, citation: s.citation });
        for (const [p, v] of s.obs || []) { const y = yearOf(p); if (y < start || y > end) continue; records.push({ entity: "", entity_code: "", time: p, series_id: s.id, value: v }); n++; }
        if (!n) warnings.push(s.id + ": no observations in " + start + "–" + end + ".");
      }
      if ((doc.failed_sources || []).length) warnings.push("Last night's update could not reach: " + doc.failed_sources.join(", ") + ". Those series show the previous copy.");
      return { records, warnings, series, urls: [usmacro.url + " (copy of " + String(doc.generated || "").slice(0, 10) + ")"] };
    }
  };
  const PROVIDERS = { dbnomics, owid, unsdg, comtrade, fred, eia, climatewatch, unctad, markets, usmacro };

  /* ---------- UI ---------- */
  function resultBlock() {
    return '<div class="xs-status status" role="status" aria-live="polite"></div><div class="xs-result ds-result hidden"><h3>Retrieved observations</h3><p class="sub xs-meta"></p><div class="xs-warn"></div><div class="xs-prev"></div>' +
      '<div class="row ds-actions"><button type="button" class="btn secondary xs-csv">Download CSV</button><button type="button" class="btn secondary xs-xlsx">Download Excel</button><button type="button" class="btn xs-send">Send to Cleaning Lab</button></div><p class="sub xs-licence"></p></div>';
  }
  const yearBox = (s) => '<div class="ds-controls"><div class="field"><label>Start year</label><input type="number" class="xs-start" min="1800" max="2100" value="' + (s || 2000) + '"></div><div class="field"><label>End year</label><input type="number" class="xs-end" min="1800" max="2100" value="' + new Date().getFullYear() + '"></div></div>';
  function mount(pane, key) {
    const P = PROVIDERS[key]; if (!P) return false;
    let last = null;
    const q = s => pane.querySelector(s), status = (m, err) => { const el = q(".xs-status"); el.textContent = m; el.className = "xs-status status show" + (err ? " error" : ""); };
    const how = key === "eia" || key === "markets" ? "Needs a free API key, which stays only in this browser tab. Data are fetched by your browser straight from the provider."
      : key === "usmacro" ? "No key needed and nothing to download: these series are copied to this website every night straight from the agencies that publish them."
      : key === "fred" ? "No key needed. FRED does not let web pages fetch its data directly, so if the direct request is refused you download one CSV from FRED and drop it here."
      : key === "unctad" ? "No key needed. UNCTADstat does not let other websites fetch its data, so use the copy kept by DBnomics, or download a table from UNCTADstat and drop it here."
      : "No account or key needed" + (key === "comtrade" ? " for the free preview" : "") + ". Data are fetched by your browser straight from the provider.";
    const head = '<div class="ds-provider-head"><div><b>' + esc(P.name) + '</b><small>' + esc(how) + '</small></div></div>';
    const dropBox = (label, cls) => '<div class="field xs-drop"><div class="xs-zone" role="button" tabindex="0" aria-label="' + esc(label) + '" style="border:2px dashed #94a3b8;border-radius:12px;padding:22px 14px;text-align:center;cursor:pointer;transition:background .15s,border-color .15s"><b>' + esc(label) + '</b><br><small class="sub">Drag the file here (for example straight from your browser\'s download bar), or click to choose it.</small></div><input type="file" class="' + (cls || "xs-file") + '" accept=".csv,text/csv" hidden></div>';
    let body = "";
    if (key === "dbnomics") body =
      '<p class="sub">One search across more than 80 statistical offices, central banks and international organisations (including the Bundesbank, INSEE, the IMF and Eurostat).</p>' +
      '<div class="ds-controls"><div class="field"><label>1 · Find a dataset</label><input type="search" class="xs-q" placeholder="For example consumer prices Korea, FRED GDP, unemployment" autocomplete="off"></div><div class="field"><label>Or paste series codes (one per line)</label><textarea class="xs-ids" rows="3" placeholder="INSEE/IPC-2015/A.IPC.SO.00.00.INDICE.ENSEMBLE.FE.SO.BRUT.2015.FALSE"></textarea></div></div>' +
      '<div class="row ds-actions"><button type="button" class="btn secondary xs-search">Search</button></div><div class="ds-catalog xs-datasets" style="max-height:200px"></div>' +
      '<div class="xs-serieswrap hidden"><div class="ds-controls"><div class="field"><label>2 · Find series in <span class="xs-dsname"></span></label><input type="search" class="xs-sq" placeholder="For example KOR or annual" autocomplete="off"></div></div><div class="row ds-actions"><button type="button" class="btn secondary xs-ssearch">Show series</button><span class="sub xs-scount"></span></div><div class="ds-catalog xs-series" style="max-height:240px"></div></div>' + yearBox(1990);
    if (key === "owid") body =
      '<p class="sub">Charts from Our World in Data: energy, emissions, health, poverty, education and population, usually for every country.</p>' +
      '<div class="field"><label>1 · Charts</label><div class="ds-catalog xs-picks" style="max-height:220px">' + P.picks.map((p, i) => '<label class="ds-ind"><input type="checkbox" value="' + esc(p[0]) + '"' + (i === 0 ? " checked" : "") + '><span><b>' + esc(p[1]) + '</b><small>' + esc(p[0]) + '</small></span></label>').join("") + '</div></div>' +
      '<div class="ds-controls"><div class="field"><label>Or paste chart links or names (one per line)</label><textarea class="xs-slugs" rows="2" placeholder="https://ourworldindata.org/grapher/…"></textarea></div><div class="field"><label>2 · Countries (ISO3 codes, empty = all)</label><input class="xs-codes" placeholder="For example KOR, JPN, CHN"><label class="ds-check"><input type="checkbox" class="xs-only" checked> Countries only (leave out regions and income groups)</label></div></div>' + yearBox(1990);
    if (key === "unsdg") body =
      '<p class="sub">Official indicators for the 17 Sustainable Development Goals, compiled by the UN Statistics Division.</p>' +
      '<div class="row ds-actions"><button type="button" class="btn secondary xs-load">Load the series and country lists</button></div>' +
      '<div class="ds-columns"><div><h3>1 · Series</h3><input type="search" class="xs-sf" placeholder="Filter, for example poverty, electricity, 7.1.1" style="width:100%;margin-bottom:6px"><div class="ds-catalog xs-sl" style="max-height:260px"><p class="sub">Load the lists first.</p></div></div>' +
      '<div><h3>2 · Countries and areas</h3><input type="search" class="xs-af" placeholder="Filter countries" style="width:100%;margin-bottom:6px"><select class="xs-al" multiple size="10" aria-label="Countries and areas"></select><p class="sub">Ctrl/Command-click to select several.</p></div></div>' +
      '<label class="ds-check"><input type="checkbox" class="xs-tot" checked> Totals only (both sexes, all ages, all areas, global reporting)</label>' + yearBox(2000);
    if (key === "comtrade") body =
      '<p class="sub">Annual merchandise trade by country and Harmonized System (HS) product code, in US dollars.</p>' +
      '<div class="row ds-actions"><button type="button" class="btn secondary xs-load">Load the country list</button></div>' +
      '<div class="ds-columns"><div><h3>1 · Reporting countries</h3><input type="search" class="xs-rf" placeholder="Filter countries" style="width:100%;margin-bottom:6px"><select class="xs-rl" multiple size="10" aria-label="Reporting countries"></select></div>' +
      '<div><h3>2 · What to fetch</h3><div class="field"><label>Flow</label><select class="xs-flow"><option value="X">Exports</option><option value="M">Imports</option><option value="X,M">Exports and imports</option></select></div>' +
      '<div class="field"><label>HS codes (comma-separated)</label><input class="xs-cmd" value="TOTAL"><small class="sub">TOTAL = all goods; 27 = fuels; 84 = machinery; 85 = electrical equipment; 87 = vehicles.</small></div>' +
      '<div class="field"><label>Partner</label><select class="xs-partner"><option value="0">World (total trade)</option></select></div>' +
      '<div class="field"><label>Subscription key (optional, kept only in this browser tab)</label><input class="xs-key" type="password" autocomplete="off" placeholder="Leave empty for the free preview"></div></div></div>' + yearBox(2015);
    if (key === "fred") body =
      '<p class="sub">More than 800,000 US and international time series from the Federal Reserve Bank of St. Louis: output, prices, labour, interest rates, money and exchange rates.</p>' +
      '<p class="ds-warning">Need CPI, unemployment, payrolls, the federal funds rate or Treasury yields? The <b>US macro</b> tab has them ready instantly, with no download.</p>' +
      '<div class="field"><label>1 · Series</label><div class="ds-catalog xs-picks" style="max-height:220px">' + P.picks.map((p, i) => '<label class="ds-ind"><input type="checkbox" value="' + esc(p[0]) + '"' + (i === 0 ? " checked" : "") + '><span><b>' + esc(p[1]) + '</b><small>' + esc(p[0]) + '</small></span></label>').join("") + '</div></div>' +
      '<div class="xs-relaybox hidden"><div class="ds-controls"><div class="field"><label>Search all of FRED</label><input type="search" class="xs-sq" placeholder="For example Korea exchange rate, housing starts, industrial production" autocomplete="off"></div></div><div class="row ds-actions"><button type="button" class="btn secondary xs-ssearch">Search</button><span class="sub xs-scount"></span></div><div class="ds-catalog xs-series" style="max-height:240px"></div></div>' +
      '<div class="ds-controls"><div class="field"><label>Or paste FRED series IDs or series links (one per line)</label><textarea class="xs-ids" rows="2" placeholder="GDPC1&#10;https://fred.stlouisfed.org/series/UNRATE"></textarea><small class="sub">Find IDs with the search on fred.stlouisfed.org; the ID is the last part of a series link.</small></div></div>' + yearBox(1990) +
      '<div class="xs-fallback hidden"><p class="ds-warning xs-fbtext">FRED does not let web pages fetch its data, so this takes one file. Press the button: FRED saves one CSV with all your series. Then drag that file onto the box below.</p>' +
      '<div class="row ds-actions"><a class="btn xs-dl" target="_blank" rel="noopener noreferrer" href="#">1 · Download the CSV from FRED</a></div>' + dropBox("2 · Drop fredgraph.csv here") + '</div>' +
      '<details class="sub"><summary>Already have a FRED CSV?</summary>' + dropBox("Drop a CSV downloaded from FRED", "xs-file2") + '</details>';
    if (key === "usmacro") body =
      '<p class="sub">About 30 core US series that load instantly: consumer and producer prices, unemployment, payrolls, earnings, job openings, productivity, the federal funds rate, SOFR and Treasury yields. They come from BLS, the New York Fed and the Treasury, not from FRED.</p>' +
      '<p class="sub xs-asof"></p><input type="search" class="xs-sf" placeholder="Filter, for example CPI, payrolls, 10-year" style="width:100%;margin-bottom:6px"><div class="ds-catalog xs-sl" style="max-height:300px"><p class="sub">Loading the list…</p></div>' + yearBox(1990);
    if (key === "eia") body =
      '<p class="sub">International energy statistics for about 230 countries: production, consumption, imports, exports, reserves, capacity and CO₂ emissions by fuel, from the US Energy Information Administration.</p>' +
      '<div class="ds-controls"><div class="field"><label>EIA API key (free, kept only in this browser tab)</label><input class="xs-key" type="password" autocomplete="off" placeholder="Paste your key"><small class="sub">Register at <a href="https://www.eia.gov/opendata/register.php" target="_blank" rel="noopener noreferrer">eia.gov/opendata</a>; the key arrives by email.</small></div></div>' +
      '<div class="row ds-actions"><button type="button" class="btn secondary xs-load">Load the product, activity and country lists</button></div>' +
      '<div class="ds-columns"><div><h3>1 · Products</h3><input type="search" class="xs-pf" placeholder="Filter, for example crude, coal, total energy, CO2" style="width:100%;margin-bottom:6px"><select class="xs-pl" multiple size="8" aria-label="Products"></select>' +
      '<div class="field"><label>Activity (empty = all)</label><select class="xs-al" multiple size="4" aria-label="Activities"></select></div></div>' +
      '<div><h3>2 · Countries</h3><input type="search" class="xs-cf" placeholder="Filter countries" style="width:100%;margin-bottom:6px"><select class="xs-cl" multiple size="10" aria-label="Countries"></select>' +
      '<div class="field"><label>Units (empty = all)</label><select class="xs-ul" multiple size="4" aria-label="Units"></select></div></div></div>' + yearBox(1990);
    if (key === "climatewatch") body =
      '<p class="sub">Greenhouse gas emissions by country, sector and gas from Climate Watch (World Resources Institute), with several underlying sources (Climate Watch/CAIT, PIK, UNFCCC and others).</p>' +
      '<div class="row ds-actions"><button type="button" class="btn secondary xs-load">Load the sources, gases and sectors</button></div>' +
      '<div class="ds-columns"><div><div class="field"><label>1 · Data source</label><select class="xs-src"></select></div><div class="field"><label>2 · Gases</label><select class="xs-gas" multiple size="5" aria-label="Gases"></select></div></div>' +
      '<div><div class="field"><label>3 · Sectors</label><select class="xs-sec" multiple size="8" aria-label="Sectors"></select></div></div></div>' +
      '<div class="ds-controls"><div class="field"><label>4 · Countries (ISO3 codes, empty = all)</label><input class="xs-codes" value="KOR" placeholder="For example KOR, JPN, CHN"></div></div>' + yearBox(1990);
    if (key === "unctad") body =
      '<p class="sub">Trade, foreign direct investment, maritime transport, commodity prices and development statistics from UN Trade and Development (UNCTAD).</p>' +
      '<h3>A · Fetch now from the copy kept by DBnomics</h3><p class="sub">Quick, but DBnomics may hold an older release than UNCTADstat. Check the last year before you rely on it.</p>' +
      '<div class="row ds-actions"><button type="button" class="btn secondary xs-load">Load the UNCTAD datasets</button></div><div class="ds-catalog xs-datasets" style="max-height:200px"></div>' +
      '<div class="xs-serieswrap hidden"><div class="ds-controls"><div class="field"><label>Find series in <span class="xs-dsname"></span></label><input type="search" class="xs-sq" placeholder="For example Korea or KOR" autocomplete="off"></div></div><div class="row ds-actions"><button type="button" class="btn secondary xs-ssearch">Show series</button><span class="sub xs-scount"></span></div><div class="ds-catalog xs-series" style="max-height:240px"></div></div>' + yearBox(1990) +
      '<h3>B · Latest release from UNCTADstat</h3><p class="sub">Open the <a href="' + P.site + '" target="_blank" rel="noopener noreferrer">UNCTADstat Data Centre</a>, pick a table (for example: ' + esc(P.tables.slice(0, 4).join("; ")) + '), choose countries and years, export it as CSV, and choose the file here.</p>' + dropBox("Drop the CSV exported from UNCTADstat");
    if (key === "markets") body =
      '<p class="sub">Stock and index prices, exchange rates and commodity prices (oil, gas, metals and crops) through Alpha Vantage.</p>' +
      '<div class="ds-controls"><div class="field"><label>Alpha Vantage key (free, kept only in this browser tab)</label><input class="xs-key" type="password" autocomplete="off" placeholder="Paste your key"><small class="sub">Get one at <a href="https://www.alphavantage.co/support/#api-key" target="_blank" rel="noopener noreferrer">alphavantage.co</a>. Free keys allow about 25 requests a day; each symbol is one request.</small></div>' +
      '<div class="field"><label>What to fetch</label><select class="xs-kind"><option value="stock">Stocks, ETFs and funds</option><option value="fx">Exchange rates</option><option value="commodity">Commodity prices</option></select></div>' +
      '<div class="field"><label>Frequency</label><select class="xs-freq"></select></div></div>' +
      '<div class="xs-k-stock"><div class="ds-controls"><div class="field"><label>Symbols (comma-separated, up to 5)</label><input class="xs-sym" placeholder="For example SPY, IBM, EWY"></div><div class="field"><label>Find a symbol</label><input type="search" class="xs-sq" placeholder="Company or fund name"><button type="button" class="btn secondary xs-ssearch" style="margin-top:6px">Search</button></div></div><div class="ds-catalog xs-series" style="max-height:180px"></div></div>' +
      '<div class="xs-k-fx hidden"><div class="field"><label>Currency pairs, FROM/TO (comma-separated, up to 5)</label><input class="xs-pairs" value="USD/KRW" placeholder="USD/KRW, EUR/USD"><small class="sub">USD/KRW gives Korean won per US dollar.</small></div></div>' +
      '<div class="xs-k-commodity hidden"><div class="ds-catalog xs-picks" style="max-height:200px">' + P.commodities.map((c, i) => '<label class="ds-ind"><input type="checkbox" value="' + esc(c[0]) + '"' + (i === 0 ? " checked" : "") + '><span><b>' + esc(c[1]) + '</b><small>' + esc(c[0]) + '</small></span></label>').join("") + '</div></div>' + yearBox(2000);
    const fetchLabel = key === "unctad" ? "Fetch the ticked DBnomics series" : "Fetch data";
    pane.innerHTML = '<div class="ds-provider">' + head + body + '<div class="row ds-actions"><button type="button" class="btn xs-fetch">' + fetchLabel + '</button></div>' + resultBlock() + '</div>';
    q(".xs-licence").textContent = "Source: " + P.name + " (" + P.site + "). " + P.licence + " Observations may be revised; check the provider's metadata before publishing.";

    // provider-specific controls
    let dataset = null, sdgSeries = [], areas = [], reporters = [];
    const keyStore = { eia: "oesEiaKey", markets: "oesAlphaVantageKey", comtrade: "oesComtradeKey" }[key];
    const readKey = () => { const k = (q(".xs-key") && q(".xs-key").value || "").trim(); try { if (keyStore) { if (k) sessionStorage.setItem(keyStore, k); else sessionStorage.removeItem(keyStore); } } catch (e) { /* storage optional */ } return k; };
    if (keyStore && key !== "comtrade") { try { const k = sessionStorage.getItem(keyStore); if (k) q(".xs-key").value = k; } catch (e) { /* storage optional */ } }
    const multiFill = (sel, items, filter, keepDefault) => { const t = (filter || "").trim().toLowerCase(), keep = new Set([...sel.selectedOptions].map(o => o.value)); if (keepDefault) keepDefault.forEach(v => keep.add(v));
      sel.innerHTML = items.filter(x => keep.has(x.id) || !t || (x.name + " " + x.id).toLowerCase().includes(t)).slice(0, 600).map(x => '<option value="' + esc(x.id) + '"' + (keep.has(x.id) ? " selected" : "") + '>' + esc(x.name) + (x.name !== x.id ? " (" + esc(x.id) + ")" : "") + '</option>').join(""); };
    const showDbnSeries = async () => {
      if (!dataset) return; status("Loading series…");
      try { const r = await dbnomics.searchSeries(dataset.provider, dataset.code, q(".xs-sq").value.trim()); const host = q(".xs-series"), keep = new Set([...host.querySelectorAll("input:checked")].map(i => i.value));
        host.innerHTML = r.items.map(x => '<label class="ds-ind"><input type="checkbox" value="' + esc(x.id) + '"' + (keep.has(x.id) ? " checked" : "") + '><span><b>' + esc(x.name) + '</b><small>' + esc(x.id) + '</small></span></label>').join("") || '<p class="sub">No series match.</p>';
        q(".xs-scount").textContent = r.total > r.items.length ? "Showing " + r.items.length + " of " + r.total.toLocaleString() + "; type to narrow." : r.items.length + " series"; status("Tick the series you need, then fetch."); }
      catch (e) { status(e.message, true); }
    };
    let relay = "";
    if (key === "fred") {
      P.relayUrl().then(u => { relay = u; if (!u) return;
        q(".xs-relaybox").classList.remove("hidden");
        q(".ds-provider-head small").textContent = "No key or download needed: series come straight from FRED through the OES relay. Nothing is stored.";
        q(".xs-licence").textContent = "Source: FRED, Federal Reserve Bank of St. Louis (" + P.site + "). " + P.notice + " FRED API terms of use: " + P.termsUrl + ". " + P.licence;
        status("Search FRED or tick series, then fetch.");
      });
      const find = async () => { const t = q(".xs-sq").value.trim(); if (!t || !relay) return; status("Searching FRED…");
        try { const list = await P.searchRelay(relay, t), host = q(".xs-series"), keep = new Set([...host.querySelectorAll("input:checked")].map(i => i.value));
          host.innerHTML = list.map(x => '<label class="ds-ind"><input type="checkbox" value="' + esc(x.id) + '"' + (keep.has(x.id) ? " checked" : "") + '><span><b>' + esc(x.title) + '</b><small>' + esc(x.id) + ' · ' + esc([x.frequency, x.units, x.seasonal_adjustment].filter(Boolean).join(" · ")) + ' · ' + esc(String(x.start || "").slice(0, 4)) + ' to ' + esc(String(x.end || "").slice(0, 4)) + '</small></span></label>').join("") || '<p class="sub">No series found.</p>';
          q(".xs-scount").textContent = list.length + " most popular matches"; status("Tick the series you need, then fetch."); }
        catch (e) { status(e.message, true); } };
      q(".xs-ssearch").onclick = find; q(".xs-sq").onkeydown = e => { if (e.key === "Enter") find(); };
    }
    if (key === "unctad") {
      q(".xs-load").onclick = async () => { status("Loading the UNCTAD datasets kept by DBnomics…"); try { const list = await P.listDatasets(); q(".xs-datasets")._list = list; q(".xs-datasets").innerHTML = list.length ? list.map((d, i) => '<button type="button" class="ds-ind" data-i="' + i + '" style="width:100%;text-align:left;border:0;background:none"><span><b>' + esc(d.name) + '</b><small>UNCTAD/' + esc(d.code) + ' · ' + (d.n || 0).toLocaleString() + ' series</small></span></button>').join("") : '<p class="sub">DBnomics lists no UNCTAD datasets right now. Use route B.</p>'; status(list.length + " datasets. Pick one."); } catch (e) { status(e.message, true); } };
      q(".xs-datasets").onclick = e => { const b = e.target.closest("[data-i]"); if (!b) return; dataset = q(".xs-datasets")._list[+b.dataset.i]; q(".xs-dsname").textContent = "UNCTAD/" + dataset.code; q(".xs-serieswrap").classList.remove("hidden"); showDbnSeries(); };
      q(".xs-ssearch").onclick = showDbnSeries; q(".xs-sq").onkeydown = e => { if (e.key === "Enter") showDbnSeries(); };
    }
    let eiaLists = null, cwMeta = null, usDoc = null;
    if (key === "usmacro") {
      const fill = () => { if (!usDoc) return; const t = q(".xs-sf").value.trim().toLowerCase(), host = q(".xs-sl"), keep = new Set([...host.querySelectorAll("input:checked")].map(i => i.value)); let g = "";
        host.innerHTML = usDoc.series.filter(x => keep.has(x.id) || !t || (x.id + " " + x.title + " " + x.source + " " + x.group).toLowerCase().includes(t)).map(x => (x.group !== g ? '<h3 style="margin:8px 0 4px">' + esc(g = x.group) + '</h3>' : '') +
          '<label class="ds-ind"><input type="checkbox" value="' + esc(x.id) + '"' + (keep.has(x.id) ? " checked" : "") + '><span><b>' + esc(x.title) + '</b><small>' + esc(x.id) + ' · ' + esc(x.unit) + ' · ' + esc(x.frequency) + ', ' + esc(x.first || "?") + ' to ' + esc(x.last || "?") + ' · ' + esc(x.source) + '</small></span></label>').join("") || '<p class="sub">No series match.</p>'; };
      P.load().then(j => { usDoc = j; q(".xs-asof").textContent = "Copy made " + String(j.generated || "").replace("T", " ").slice(0, 16) + " UTC · " + j.series.length + " series"; fill(); status("Tick the series you need, then fetch."); })
        .catch(e => { q(".xs-sl").innerHTML = ""; status(e.message, true); });
      q(".xs-sf").oninput = fill;
    }
    if (key === "eia") {
      const refill = () => { if (!eiaLists) return; multiFill(q(".xs-pl"), eiaLists.products, q(".xs-pf").value); multiFill(q(".xs-cl"), eiaLists.countries, q(".xs-cf").value); };
      q(".xs-load").onclick = async () => { const k = readKey(); if (!k) return status("Enter your EIA API key first.", true); status("Loading the EIA lists…");
        try { const [products, activities, countries, units] = await Promise.all(["productId", "activityId", "countryRegionId", "unit"].map(f => P.facet(f, k))); eiaLists = { products, activities, countries, units };
          multiFill(q(".xs-pl"), products, "", ["44"]); multiFill(q(".xs-al"), activities, ""); multiFill(q(".xs-cl"), countries, "", ["KOR"]); multiFill(q(".xs-ul"), units, "");
          status(products.length + " products, " + countries.length + " countries and areas loaded."); } catch (e) { status(e.message, true); } };
      q(".xs-pf").oninput = refill; q(".xs-cf").oninput = refill;
    }
    if (key === "climatewatch") {
      const fillSec = () => { const src = cwMeta.sources.find(x => x.id === q(".xs-src").value), ok = src && src.sector_ids.length ? new Set(src.sector_ids) : null, okG = src && src.gas_ids.length ? new Set(src.gas_ids) : null;
        const secs = cwMeta.sectors.filter(x => !ok || ok.has(x.id)), byId = new Map(cwMeta.sectors.map(x => [x.id, x]));
        q(".xs-sec").innerHTML = secs.map(x => '<option value="' + esc(x.id) + '"' + (/^total/i.test(x.name) && !x.parent ? " selected" : "") + '>' + (x.parent ? "· " : "") + esc(x.name) + (x.parent && byId.get(x.parent) ? " (" + esc(byId.get(x.parent).name) + ")" : "") + '</option>').join("");
        if (![...q(".xs-sec").selectedOptions].length && q(".xs-sec").options[0]) q(".xs-sec").options[0].selected = true;
        q(".xs-gas").innerHTML = cwMeta.gases.filter(g => !okG || okG.has(g.id)).map(g => '<option value="' + esc(g.id) + '"' + (/all ghg|^ghg$|kyotoghg/i.test(g.name) ? " selected" : "") + '>' + esc(g.name) + '</option>').join("");
        if (![...q(".xs-gas").selectedOptions].length && q(".xs-gas").options[0]) q(".xs-gas").options[0].selected = true; };
      q(".xs-load").onclick = async () => { status("Loading Climate Watch lists…"); try { cwMeta = await P.meta(); q(".xs-src").innerHTML = cwMeta.sources.map(x => '<option value="' + esc(x.id) + '">' + esc(x.name) + '</option>').join(""); fillSec(); status(cwMeta.sources.length + " sources, " + cwMeta.gases.length + " gases and " + cwMeta.sectors.length + " sectors loaded."); } catch (e) { status(e.message, true); } };
      q(".xs-src").onchange = () => cwMeta && fillSec();
    }
    if (key === "markets") {
      const freqs = { stock: [["monthly", "Monthly"], ["weekly", "Weekly"], ["daily", "Daily (last 100 days)"]], fx: [["monthly", "Monthly"], ["weekly", "Weekly"], ["daily", "Daily (last 100 days)"]], commodity: [["monthly", "Monthly"], ["quarterly", "Quarterly"], ["annual", "Annual"], ["weekly", "Weekly (oil and gas only)"], ["daily", "Daily (oil and gas only)"]] };
      const setKind = () => { const k = q(".xs-kind").value; ["stock", "fx", "commodity"].forEach(x => q(".xs-k-" + x).classList.toggle("hidden", x !== k)); q(".xs-freq").innerHTML = freqs[k].map(f => '<option value="' + f[0] + '">' + f[1] + '</option>').join(""); };
      q(".xs-kind").onchange = setKind; setKind();
      const find = async () => { const k = readKey(), t = q(".xs-sq").value.trim(); if (!k) return status("Enter your Alpha Vantage key first.", true); if (!t) return;
        status("Searching symbols…"); try { const list = await P.search(t, k); q(".xs-series").innerHTML = list.map(m => '<button type="button" class="ds-ind" data-sym="' + esc(m.symbol) + '" style="width:100%;text-align:left;border:0;background:none"><span><b>' + esc(m.symbol) + ' · ' + esc(m.name) + '</b><small>' + esc([m.type, m.region, m.currency].filter(Boolean).join(" · ")) + '</small></span></button>').join("") || '<p class="sub">No match.</p>'; status("Click a result to add it."); } catch (e) { status(e.message, true); } };
      q(".xs-ssearch").onclick = find; q(".xs-sq").onkeydown = e => { if (e.key === "Enter") find(); };
      q(".xs-series").onclick = e => { const b = e.target.closest("[data-sym]"); if (!b) return; const cur = q(".xs-sym").value.split(/[\s,;]+/).filter(Boolean); if (!cur.includes(b.dataset.sym)) cur.push(b.dataset.sym); q(".xs-sym").value = cur.join(", "); };
    }
    if (key === "dbnomics") {
      const search = async () => {
        const text = q(".xs-q").value.trim(); if (!text) return status("Type a few words to search.", true);
        status("Searching DBnomics…");
        try { const list = await P.searchDatasets(text); q(".xs-datasets").innerHTML = list.length ? list.map((d, i) => '<button type="button" class="ds-ind" data-i="' + i + '" style="width:100%;text-align:left;border:0;background:none"><span><b>' + esc(d.name) + '</b><small>' + esc(d.provider + "/" + d.code) + ' · ' + esc(d.providerName) + ' · ' + (d.n || 0).toLocaleString() + ' series</small></span></button>').join("") : '<p class="sub">No dataset found.</p>'; q(".xs-datasets")._list = list; status(list.length + " datasets found. Pick one."); }
        catch (e) { status(e.message, true); }
      };
      const showSeries = async () => {
        if (!dataset) return; status("Loading series…");
        try { const r = await P.searchSeries(dataset.provider, dataset.code, q(".xs-sq").value.trim()); const host = q(".xs-series"), keep = new Set([...host.querySelectorAll("input:checked")].map(i => i.value));
          host.innerHTML = r.items.map(s => '<label class="ds-ind"><input type="checkbox" value="' + esc(s.id) + '"' + (keep.has(s.id) ? " checked" : "") + '><span><b>' + esc(s.name) + '</b><small>' + esc(s.id) + '</small></span></label>').join("") || '<p class="sub">No series match.</p>';
          q(".xs-scount").textContent = r.total > r.items.length ? "Showing " + r.items.length + " of " + r.total.toLocaleString() + "; type to narrow." : r.items.length + " series"; status("Tick the series you need, then fetch."); }
        catch (e) { status(e.message, true); }
      };
      q(".xs-search").onclick = search; q(".xs-q").onkeydown = e => { if (e.key === "Enter") search(); };
      q(".xs-datasets").onclick = e => { const b = e.target.closest("[data-i]"); if (!b) return; dataset = q(".xs-datasets")._list[+b.dataset.i]; q(".xs-dsname").textContent = dataset.provider + "/" + dataset.code; q(".xs-serieswrap").classList.remove("hidden"); showSeries(); };
      q(".xs-ssearch").onclick = showSeries; q(".xs-sq").onkeydown = e => { if (e.key === "Enter") showSeries(); };
    }
    if (key === "unsdg") {
      const fillSeries = () => { const t = q(".xs-sf").value.trim().toLowerCase(), host = q(".xs-sl"), keep = new Set([...host.querySelectorAll("input:checked")].map(i => i.value)); host.innerHTML = sdgSeries.filter(s => keep.has(s.code) || !t || (s.code + " " + s.name + " " + s.indicator).toLowerCase().includes(t)).slice(0, 300).map(s => '<label class="ds-ind"><input type="checkbox" value="' + esc(s.code) + '"' + (keep.has(s.code) ? " checked" : "") + '><span><b>' + esc(s.name) + '</b><small>' + esc(s.code) + ' · indicator ' + esc(s.indicator || "") + '</small></span></label>').join(""); };
      const fillAreas = () => { const t = q(".xs-af").value.trim().toLowerCase(), sel = q(".xs-al"), keep = new Set([...sel.selectedOptions].map(o => o.value)); sel.innerHTML = areas.filter(a => keep.has(a.code) || !t || a.name.toLowerCase().includes(t)).map(a => '<option value="' + esc(a.code) + '"' + (keep.has(a.code) ? " selected" : "") + '>' + esc(a.name) + '</option>').join(""); };
      q(".xs-load").onclick = async () => { status("Loading the SDG series and country lists…"); try { [sdgSeries, areas] = await Promise.all([P.listSeries(), P.listAreas()]); fillSeries(); fillAreas(); const kor = [...q(".xs-al").options].find(o => o.value === "410"); if (kor) kor.selected = true; status(sdgSeries.length + " series and " + areas.length + " areas loaded."); } catch (e) { status(e.message, true); } };
      q(".xs-sf").oninput = fillSeries; q(".xs-af").oninput = fillAreas;
    }
    if (key === "comtrade") {
      const fill = () => { const t = q(".xs-rf").value.trim().toLowerCase(), sel = q(".xs-rl"), keep = new Set([...sel.selectedOptions].map(o => o.value)); sel.innerHTML = reporters.filter(r => keep.has(r.code) || !t || (r.name + " " + r.iso3).toLowerCase().includes(t)).map(r => '<option value="' + esc(r.code) + '"' + (keep.has(r.code) ? " selected" : "") + '>' + esc(r.name) + (r.iso3 ? " (" + esc(r.iso3) + ")" : "") + '</option>').join(""); };
      q(".xs-load").onclick = async () => { status("Loading the UN Comtrade country list…"); try { reporters = await P.listReporters(); fill(); const kor = [...q(".xs-rl").options].find(o => o.value === "410"); if (kor) kor.selected = true; q(".xs-partner").innerHTML = '<option value="0">World (total trade)</option>' + reporters.map(r => '<option value="' + esc(r.code) + '">' + esc(r.name) + '</option>').join(""); status(reporters.length + " countries loaded."); } catch (e) { status(e.message, true); } };
      q(".xs-rf").oninput = fill;
      try { const k = sessionStorage.getItem("oesComtradeKey"); if (k) q(".xs-key").value = k; } catch (e) { /* storage optional */ }
    }

    const finish = (r, s, e) => {
        if (!r.records.length) { status("No observations for this selection. " + r.warnings.join(" "), true); return; }
        const sh = shape(r.records);
        last = { s: sh, meta: { provider: P.name, provider_id: key, fetched_at: new Date().toISOString(), start_year: s, end_year: e, series: r.series, entities: [], query_urls: r.urls.map(u => u.replace(/([?&])subscription-key=[^&]*/i, "$1")), warnings: r.warnings, records: r.records.length, license: P.licence,
          citation: P.name + ". " + r.series.slice(0, 6).map(x => x.title).join("; ") + (r.series.length > 6 ? "; …" : "") + ". Retrieved " + new Date().toISOString().slice(0, 10) + " from " + P.site } };
        q(".xs-meta").textContent = r.records.length.toLocaleString() + " observations · " + r.series.length + " series · " + (sh.layout === "wide" ? "one column per series" : "long layout (mixed frequencies kept apart)");
        q(".xs-warn").innerHTML = r.warnings.map(w => '<p class="ds-warning">' + esc(w) + '</p>').join("");
        q(".xs-prev").innerHTML = '<div class="table-wrap"><table class="diagnostic-table"><thead><tr>' + sh.headers.map(h => "<th>" + esc(h) + "</th>").join("") + "</tr></thead><tbody>" + sh.rows.slice(0, 25).map(row => "<tr>" + row.map(v => "<td>" + (v == null ? "<em>Missing</em>" : esc(v)) + "</td>").join("") + "</tr>").join("") + "</tbody></table></div>";
        q(".xs-result").classList.remove("hidden");
        status("Done: " + r.records.length.toLocaleString() + " observations. Download them or send them to the Cleaning Lab.");
    };
    const years = () => { const s = +q(".xs-start").value, e = +q(".xs-end").value; if (!(s <= e)) { status("Start year must not be after end year.", true); return null; } return [s, e]; };
    const takeFile = async f => {
      if (!f) return; const ye = years(); if (!ye) return;
      if (!/\.csv$|\.txt$/i.test(f.name || "") && !/csv|text/.test(f.type || "")) return status(f.name + " is not a CSV file. Choose the .csv file you downloaded.", true);
      q(".xs-result").classList.add("hidden"); status("Reading " + f.name + "…");
      try { const text = await readFile(f); const r = key === "fred" ? P.parseCsvText(text, ye[0], ye[1]) : P.parseTable(text, ye[0], ye[1], f.name); r.urls = ["file: " + f.name]; finish(r, ye[0], ye[1]); }
      catch (err) { status(err.message || "Could not read the file.", true); }
    };
    const glow = (z, on) => { if (!z) return; z.style.background = on ? "rgba(37,99,235,.08)" : ""; z.style.borderColor = on ? "#2563eb" : "#94a3b8"; };
    pane.querySelectorAll(".xs-drop").forEach(box => {
      const zone = box.querySelector(".xs-zone"), input = box.querySelector("input[type=file]");
      input.onchange = async () => { const f = input.files && input.files[0]; await takeFile(f); input.value = ""; };
      zone.onclick = () => input.click();
      zone.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); input.click(); } };
    });
    if (key === "fred" || key === "unctad") {
      // the whole provider box takes a dropped file, so the target is hard to miss
      const host = pane.querySelector(".ds-provider"), zoneFor = () => [...pane.querySelectorAll(".xs-zone")].find(z => z.offsetParent !== null) || pane.querySelector(".xs-zone");
      host.addEventListener("dragover", e => { if (e.dataTransfer && [...(e.dataTransfer.types || [])].includes("Files")) { e.preventDefault(); e.dataTransfer.dropEffect = "copy"; glow(zoneFor(), true); } });
      host.addEventListener("dragleave", e => { if (!host.contains(e.relatedTarget)) pane.querySelectorAll(".xs-zone").forEach(z => glow(z, false)); });
      host.addEventListener("drop", e => { if (!e.dataTransfer || !e.dataTransfer.files || !e.dataTransfer.files.length) return; e.preventDefault(); pane.querySelectorAll(".xs-zone").forEach(z => glow(z, false)); takeFile(e.dataTransfer.files[0]); });
    }
    if (key === "fred") q(".xs-dl").addEventListener("click", e => {
      if (q(".xs-dl").getAttribute("href") === "#") { e.preventDefault(); return status("Press Fetch data first, so the download includes your series.", true); }
      q(".xs-fbtext").textContent = "FRED is saving fredgraph.csv. When it appears in your browser's download bar, drag it onto the box below (or click the box and pick it from Downloads).";
      const z = q(".xs-fallback .xs-zone"); glow(z, true); setTimeout(() => glow(z, false), 4000);
      if (z.scrollIntoView) z.scrollIntoView({ behavior: "smooth", block: "center" });
    });
    q(".xs-fetch").onclick = async () => {
      const ye = years(); if (!ye) return; const [s, e] = ye;
      q(".xs-fetch").disabled = true; q(".xs-result").classList.add("hidden");
      let fredIds = null;
      try {
        let r;
        if (key === "fred") { fredIds = [...new Set([...[...q(".xs-picks").querySelectorAll("input:checked")].map(i => i.value), ...[...q(".xs-series").querySelectorAll("input:checked")].map(i => i.value), ...P.parseIds(q(".xs-ids").value)])];
          if (fredIds.length) { q(".xs-dl").href = P.csvUrl(fredIds, s, e); }
          if (relay) { try { r = await P.fetchRelay(relay, fredIds, s, e, status); } catch (err) { if (!/did not complete/.test(err.message || "")) throw err; r = null; } }
          if (!r) r = await P.fetch(fredIds, s, e, status); }
        if (key === "eia") r = await P.fetch(readKey(), [...q(".xs-pl").selectedOptions].map(o => o.value), [...q(".xs-al").selectedOptions].map(o => o.value), [...q(".xs-cl").selectedOptions].map(o => o.value), [...q(".xs-ul").selectedOptions].map(o => o.value), s, e, status);
        if (key === "usmacro") { if (!usDoc) throw new Error("The list has not loaded yet."); r = P.fetch(usDoc, [...q(".xs-sl").querySelectorAll("input:checked")].map(i => i.value), s, e); }
        if (key === "climatewatch") r = await P.fetch(q(".xs-src").value, [...q(".xs-gas").selectedOptions].map(o => o.value), [...q(".xs-sec").selectedOptions].map(o => o.value), q(".xs-codes").value.split(/[\s,;]+/).map(x => x.trim().toUpperCase()).filter(Boolean), s, e, status);
        if (key === "unctad") { const ids = [...q(".xs-series").querySelectorAll("input:checked")].map(i => i.value); if (!ids.length) throw new Error("Load the UNCTAD datasets, pick one and tick series first, or use route B with a file from UNCTADstat."); r = await dbnomics.fetch(ids, s, e, status); }
        if (key === "markets") { const kind = q(".xs-kind").value;
          const items = kind === "stock" ? q(".xs-sym").value.split(/[\s,;]+/).map(x => x.trim().toUpperCase()).filter(Boolean) : kind === "fx" ? q(".xs-pairs").value.split(/[\s,;]+/).map(x => x.trim().toUpperCase()).filter(x => /^[A-Z]{3}\/[A-Z]{3}$/.test(x)) : [...q(".xs-picks").querySelectorAll("input:checked")].map(i => i.value);
          r = await P.fetch(readKey(), kind, items, q(".xs-freq").value, s, e, status); }
        if (key === "dbnomics") r = await P.fetch([...new Set([...[...q(".xs-series").querySelectorAll("input:checked")].map(i => i.value), ...P.parseIds(q(".xs-ids").value)])], s, e, status);
        if (key === "owid") { const slugs = [...new Set([...[...q(".xs-picks").querySelectorAll("input:checked")].map(i => i.value), ...q(".xs-slugs").value.split(/\n|,(?=\s*https?:)/).map(P.slugOf).filter(Boolean)])]; r = await P.fetch(slugs, q(".xs-codes").value.split(/[\s,;]+/).filter(Boolean), s, e, q(".xs-only").checked, status); }
        if (key === "unsdg") r = await P.fetch([...q(".xs-sl").querySelectorAll("input:checked")].map(i => i.value), [...q(".xs-al").selectedOptions].map(o => ({ code: o.value, name: o.textContent })), s, e, q(".xs-tot").checked, status);
        if (key === "comtrade") { const k = q(".xs-key").value.trim(); try { if (k) sessionStorage.setItem("oesComtradeKey", k); else sessionStorage.removeItem("oesComtradeKey"); } catch (err) { /* storage optional */ }
          r = await P.fetch([...q(".xs-rl").selectedOptions].map(o => reporters.find(x => x.code === o.value)).filter(Boolean), q(".xs-partner").value, q(".xs-flow").value.split(","), q(".xs-cmd").value.split(/[\s,;]+/).filter(Boolean), s, e, k, status); }
        finish(r, s, e);
      } catch (err) {
        if (key === "fred" && fredIds && fredIds.length && /did not complete/.test(err.message || "")) { q(".xs-fallback").classList.remove("hidden"); status("FRED does not allow this page to fetch directly. Use the download button below, then choose the file.", true); }
        else status(err.message || "Request failed.", true);
      }
      finally { q(".xs-fetch").disabled = false; }
    };
    q(".xs-csv").onclick = () => last && save("oes_" + key + "_data.csv", "\ufeff" + csvText(last.s.headers, last.s.rows), "text/csv;charset=utf-8");
    q(".xs-xlsx").onclick = () => { if (!last) return; if (!root.XLSX) return status("Excel export library is unavailable. Use CSV.", true); const b = XLSX.utils.book_new(); XLSX.utils.book_append_sheet(b, XLSX.utils.aoa_to_sheet([last.s.headers, ...last.s.rows]), P.name.slice(0, 28)); XLSX.writeFile(b, "oes_" + key + "_data.xlsx"); };
    q(".xs-send").onclick = () => { if (!last || typeof root.OESDataCleaningLoad !== "function") return; root.OESDataCleaningLoad([last.s.headers, ...last.s.rows], key + "_data.csv", last.meta); const up = document.getElementById("uploadPanel"); if (up && up.scrollIntoView) up.scrollIntoView({ behavior: "smooth", block: "start" }); };
    return true;
  }

  const api = { providers: PROVIDERS, has: k => !!PROVIDERS[k], mount, shape, parseCsv };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.OESExtraSources = api;
})(typeof self !== "undefined" ? self : this);
