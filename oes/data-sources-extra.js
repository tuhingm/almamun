/* OES Data Sources — DBnomics, Our World in Data, UN SDG Global Database and UN Comtrade (browser-only, no server) */
(function (root) {
  "use strict";
  const esc = v => String(v == null ? "" : v).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const DBN = "https://api.db.nomics.world/v22";
  const OWID = "https://ourworldindata.org/grapher/";
  const SDG = "https://unstats.un.org/sdgapi/v1/sdg";
  const CT = "https://comtradeapi.un.org";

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

  const PROVIDERS = { dbnomics, owid, unsdg, comtrade };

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
    const head = '<div class="ds-provider-head"><div><b>' + esc(P.name) + '</b><small>No account or key needed' + (key === "comtrade" ? " for the free preview" : "") + '. Data are fetched by your browser straight from the provider.</small></div></div>';
    let body = "";
    if (key === "dbnomics") body =
      '<p class="sub">One search across more than 80 statistical offices, central banks and international organisations (including the Federal Reserve\'s FRED, the Bundesbank, INSEE, the IMF and Eurostat).</p>' +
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
    pane.innerHTML = '<div class="ds-provider">' + head + body + '<div class="row ds-actions"><button type="button" class="btn xs-fetch">Fetch data</button></div>' + resultBlock() + '</div>';
    q(".xs-licence").textContent = "Source: " + P.name + " (" + P.site + "). " + P.licence + " Observations may be revised; check the provider's metadata before publishing.";

    // provider-specific controls
    let dataset = null, sdgSeries = [], areas = [], reporters = [];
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

    q(".xs-fetch").onclick = async () => {
      const s = +q(".xs-start").value, e = +q(".xs-end").value;
      if (!(s <= e)) return status("Start year must not be after end year.", true);
      q(".xs-fetch").disabled = true; q(".xs-result").classList.add("hidden");
      try {
        let r;
        if (key === "dbnomics") r = await P.fetch([...new Set([...[...q(".xs-series").querySelectorAll("input:checked")].map(i => i.value), ...P.parseIds(q(".xs-ids").value)])], s, e, status);
        if (key === "owid") { const slugs = [...new Set([...[...q(".xs-picks").querySelectorAll("input:checked")].map(i => i.value), ...q(".xs-slugs").value.split(/\n|,(?=\s*https?:)/).map(P.slugOf).filter(Boolean)])]; r = await P.fetch(slugs, q(".xs-codes").value.split(/[\s,;]+/).filter(Boolean), s, e, q(".xs-only").checked, status); }
        if (key === "unsdg") r = await P.fetch([...q(".xs-sl").querySelectorAll("input:checked")].map(i => i.value), [...q(".xs-al").selectedOptions].map(o => ({ code: o.value, name: o.textContent })), s, e, q(".xs-tot").checked, status);
        if (key === "comtrade") { const k = q(".xs-key").value.trim(); try { if (k) sessionStorage.setItem("oesComtradeKey", k); else sessionStorage.removeItem("oesComtradeKey"); } catch (err) { /* storage optional */ }
          r = await P.fetch([...q(".xs-rl").selectedOptions].map(o => reporters.find(x => x.code === o.value)).filter(Boolean), q(".xs-partner").value, q(".xs-flow").value.split(","), q(".xs-cmd").value.split(/[\s,;]+/).filter(Boolean), s, e, k, status); }
        if (!r.records.length) { status("No observations for this selection. " + r.warnings.join(" "), true); return; }
        const sh = shape(r.records);
        last = { s: sh, meta: { provider: P.name, provider_id: key, fetched_at: new Date().toISOString(), start_year: s, end_year: e, series: r.series, entities: [], query_urls: r.urls.map(u => u.replace(/([?&])subscription-key=[^&]*/i, "$1")), warnings: r.warnings, records: r.records.length, license: P.licence,
          citation: P.name + ". " + r.series.slice(0, 6).map(x => x.title).join("; ") + (r.series.length > 6 ? "; …" : "") + ". Retrieved " + new Date().toISOString().slice(0, 10) + " from " + P.site } };
        q(".xs-meta").textContent = r.records.length.toLocaleString() + " observations · " + r.series.length + " series · " + (sh.layout === "wide" ? "one column per series" : "long layout (mixed frequencies kept apart)");
        q(".xs-warn").innerHTML = r.warnings.map(w => '<p class="ds-warning">' + esc(w) + '</p>').join("");
        q(".xs-prev").innerHTML = '<div class="table-wrap"><table class="diagnostic-table"><thead><tr>' + sh.headers.map(h => "<th>" + esc(h) + "</th>").join("") + "</tr></thead><tbody>" + sh.rows.slice(0, 25).map(row => "<tr>" + row.map(v => "<td>" + (v == null ? "<em>Missing</em>" : esc(v)) + "</td>").join("") + "</tr>").join("") + "</tbody></table></div>";
        q(".xs-result").classList.remove("hidden");
        status("Done: " + r.records.length.toLocaleString() + " observations. Download them or send them to the Cleaning Lab.");
      } catch (err) { status(err.message || "Request failed.", true); }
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
