// Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
/* Designed and implemented by Dr Tuhin Al Mamun.
   All options of Dynare's estimation command as a form (DSGE Lab and Model Maker). Every choice is written into the command of the file, and a
   command typed in the file fills the form. Names and default values follow the reference manual of Dynare 7. */
const OESEstimation = (() => {
"use strict";
/* type: flag | num | text | pick (choices [value, words]) | word (a choice in quotes) | one (one of several flags) | value (a number, or the bare option) | list
   of: the list of names and values that the setting belongs to; when: {option: values that make the setting count}; drop: options that cannot stand next to it */
const MODES = [["", "5 · newrat (Dynare's choice)"], ["4", "4 · csminwel of Chris Sims"], ["1", "1 · fmincon"], ["3", "3 · fminunc"], ["7", "7 · fminsearch"], ["8", "8 · Nelder-Mead simplex"], ["2", "2 · Simulated annealing"], ["10", "10 · simpsa"], ["9", "9 · CMA-ES (slow, for many peaks)"], ["6", "6 · Monte Carlo search"], ["101", "101 · SolveOpt"], ["0", "0 · No search"]];
const RW = ["", "random_walk_metropolis_hastings", "independent_metropolis_hastings"], TARB = "tailored_random_block_metropolis_hastings", P = "posterior_sampler_options", F = "particle_filter_options", HIGH = {order: ["2", "3"]};
const GROUPS = [
  ["Data and sample", [
    ["first_obs", "text", "First observation", "1", "[20:30] estimates on a rolling window; it needs forecast."],
    ["nobs", "text", "Number of observations", "all", "[80:100] adds one period at a time; it needs forecast."],
    ["presample", "num", "Periods that only start the filter", "0"],
    ["prefilter", "pick", "Mean of the series", [["", "Compare with the steady state"], ["1", "Take out the sample mean"]]],
    ["loglinear", "flag", "Log-linear model (takes logs of the model and the data)"],
    ["logdata", "flag", "The data are already in logs", "", "Together with loglinear."]]],
  ["Search for the mode", [
    ["mode_compute", "pick", "Method", MODES],
    ["additional_optimizer_steps", "text", "More methods after it", "none", "For example [8 4]."],
    ["optim", "list", "Settings of the method", "", "Names and values, for example ('MaxIter', 200, 'TolFun', 1e-6)."],
    ["mode_check", "flag", "Curves of the posterior around the mode"],
    ["mode_check_neighbourhood_size", "num", "Width of the curves", "0.5"],
    ["mode_check_number_of_points", "num", "Points of each curve", "20"],
    ["mode_check_symmetric_plots", "pick", "Curves", [["", "Same distance on both sides"], ["0", "May end at a bound"]]],
    ["analytic_derivation", "flag", "Analytic derivatives", "", "Order 1, stationary model, no missing values."],
    ["cova_compute", "pick", "Covariance at the mode", [["", "Computed"], ["0", "Not computed"]], "The usual draws need it."],
    ["use_penalized_objective_for_hessian", "flag", "Penalized objective for the Hessian"],
    ["prior_trunc", "num", "Prior mass cut off at the bounds", "1e-32"],
    ["huge_number", "num", "Number for infinite bounds", "1e7"],
    ["silent_optimizer", "flag", "Do not print the steps"],
    ["no_init_estimation_check_first_obs", "flag", "Skip the singularity check of the first period"]]],
  ["Draws from the posterior", [
    ["mh_replic", "num", "Draws in each chain", "20000", "0 finds only the mode."],
    ["mh_nblocks", "num", "Chains", "2"],
    ["mh_drop", "num", "Share of the draws dropped", "0.5"],
    ["mh_jscale", "num", "Scale of the proposals", "2.38/√n", "A quarter to a third of the draws should be accepted.", {drop: ["mh_tune_jscale", "mh_tune_guess"]}],
    ["mh_tune_jscale", "value", "Tune the scale to this acceptance rate", "off", "0.33 is usual. In place of the scale above. Adds many model evaluations.", {drop: ["mh_jscale"]}],
    ["mh_tune_guess", "num", "First guess of the tuned scale", "2.38/√n", "", {when: {mh_tune_jscale: true}}],
    ["mh_init_scale_factor", "num", "Spread of the starting points", "2"],
    ["mcmc_jumping_covariance", "pick", "Covariance of the proposals", [["", "Hessian at the mode"], ["prior_variance", "Prior variances"], ["identity_matrix", "Identity matrix"]]],
    ["mh_posterior_mode_estimation", "flag", "Skip the search and start from the prior mode"],
    ["posterior_sampling_method", "word", "Sampler", [["", "Random-walk Metropolis-Hastings"], ["independent_metropolis_hastings", "Independent Metropolis-Hastings"], [TARB, "Tailored random blocks (TaRB)"], ["slice", "Slice sampler"], ["hssmc", "Sequential Monte Carlo (Herbst-Schorfheide)"], ["dime_mcmc", "DIME ensemble sampler (Boehl)"], ["dsmh", "Dynamic striated Metropolis-Hastings"], ["online", "Online filter (Liu and West)"]]],
    ["proposal_distribution", "word", "Distribution of the proposals", [["", "Normal"], ["rand_multivariate_student", "Student t"]], "", {of: P, when: {posterior_sampling_method: [...RW, TARB]}}],
    ["student_degrees_of_freedom", "num", "Degrees of freedom of the t distribution", "3", "", {of: P, when: {posterior_sampling_method: [...RW, TARB]}}],
    ["new_block_probability", "num", "Probability of a new block", "0.25", "", {of: P, when: {posterior_sampling_method: [TARB]}}],
    ["mode_compute", "num", "Method of the search in each block", "4", "", {of: P, when: {posterior_sampling_method: [TARB]}}],
    ["slice_initialize_with_mode", "num", "Start from the mode (1 = yes)", "0", "", {of: P, when: {posterior_sampling_method: ["slice"]}}],
    ["rotated", "num", "Rotated slices (1 = yes)", "0", "Together with the start from the mode.", {of: P, when: {posterior_sampling_method: ["slice"]}}],
    ["initial_step_size", "num", "First step, share of the prior range", "0.8", "", {of: P, when: {posterior_sampling_method: ["slice"]}}],
    ["particles", "num", "Particles of the sampler", "20000", "", {of: P, when: {posterior_sampling_method: ["hssmc"]}}],
    ["steps", "num", "Steps from the prior to the posterior", "25", "", {of: P, when: {posterior_sampling_method: ["hssmc"]}}],
    ["lambda", "num", "Lambda", "2", "", {of: P, when: {posterior_sampling_method: ["hssmc"]}}],
    ["target", "num", "Acceptance rate to reach", "0.25", "", {of: P, when: {posterior_sampling_method: ["hssmc"]}}],
    ["scale", "num", "First scale of the proposals", "0.5", "", {of: P, when: {posterior_sampling_method: ["hssmc"]}}],
    ["niter", "num", "Iterations of the ensemble", "1500", "", {of: P, when: {posterior_sampling_method: ["dime_mcmc"]}}],
    ["nchain", "num", "Chains of the ensemble", "by the number of parameters", "At least 6.", {of: P, when: {posterior_sampling_method: ["dime_mcmc"]}}],
    ["tune", "num", "Last iterations that are kept", "by Dynare", "", {of: P, when: {posterior_sampling_method: ["dime_mcmc"]}}],
    ["H", "num", "Steps from the prior to the posterior", "25", "", {of: P, when: {posterior_sampling_method: ["dsmh"]}}],
    ["N", "num", "Batches of draws in each step", "200", "", {of: P, when: {posterior_sampling_method: ["dsmh"]}}],
    ["G", "num", "Groups of chains", "10", "", {of: P, when: {posterior_sampling_method: ["dsmh"]}}],
    ["M", "num", "Striations", "20", "Must divide the batches times the groups.", {of: P, when: {posterior_sampling_method: ["dsmh"]}}]]],
  ["Convergence of the chains", [
    ["nodiagnostic", "flag", "Do not compute the diagnostics"],
    ["raftery_lewis_diagnostics", "flag", "Raftery and Lewis: number of draws needed"],
    ["raftery_lewis_qrs", "text", "Quantile, precision, probability", "[0.025 0.005 0.95]"],
    ["geweke_interval", "text", "Geweke: first and last share", "[0.2 0.5]", "For one chain."],
    ["taper_steps", "text", "Geweke: tapering in percent", "[4 8 15]", "For one chain."]]],
  ["Results to compute", [
    ["bayesian_irf", "flag", "Impulse responses with intervals"],
    ["irf", "num", "Periods of the responses", "40"],
    ["irf_shocks", "text", "Only these shocks", "all", "For example (e_a, e_r)."],
    ["relative_irf", "flag", "Responses relative to the size of the shock"],
    ["moments_varendo", "flag", "Moments and variance decomposition"],
    ["ar", "num", "Lags of the autocorrelations", "5"],
    ["conditional_variance_decomposition", "text", "Variance decomposition after these periods", "none", "For example [1 4 20]. Needs the moments."],
    ["contemporaneous_correlation", "flag", "Correlations between the variables"],
    ["mh_conf_sig", "num", "Size of the intervals", "0.9"],
    ["conf_sig", "num", "Size of the forecast interval without draws", "0.9"],
    ["sub_draws", "num", "Draws used for these results", "at most 1200"],
    ["posterior_max_subsample_draws", "num", "Largest number of these draws", "1200"],
    ["no_posterior_kernel_density", "flag", "No densities of these results"],
    ["consider", "one", "Variables", [["", "The variables after the command, or the observed ones"], ["consider_all_endogenous", "All endogenous variables"], ["consider_all_endogenous_and_auxiliary", "All, with auxiliary variables"], ["consider_only_observed", "Only the observed variables"]]]]],
  ["Forecast and smoother", [
    ["forecast", "num", "Periods to forecast", "0"],
    ["smoother", "flag", "Smoothed variables with intervals"],
    ["frequentist_smoother", "pick", "Smoothed variables without draws", [["", "Computed"], ["false", "Not computed"]]],
    ["smoother_redux", "flag", "Faster smoother for large models"],
    ["filtered_vars", "flag", "One-step-ahead predictions with intervals"],
    ["filter_step_ahead", "text", "Predictions several steps ahead", "none", "For example [1:4]."],
    ["filter_covariance", "flag", "Covariance of the prediction errors"],
    ["filter_decomposition", "flag", "Shock decomposition of the predictions"],
    ["smoothed_state_uncertainty", "flag", "Variance of the smoothed variables"],
    ["selected_variables_only", "flag", "Smooth only the variables after the command"]]],
  ["Likelihood and Kalman filter", [
    ["kalman_algo", "pick", "Filter", [["", "Chosen by Dynare"], ["1", "Multivariate"], ["2", "Univariate"], ["3", "Multivariate, diffuse"], ["4", "Univariate, diffuse"], ["5", "Pruned skewed, for skewed shocks"]]],
    ["skewed_kalman_prune_tol", "num", "Skewed filter: tolerance for pruning", "0.01", "", {when: {kalman_algo: ["5"]}}],
    ["skewed_kalman_rank_deficiency_transform", "flag", "Skewed filter: transform a singular model", "", "", {when: {kalman_algo: ["5"]}}],
    ["lik_init", "pick", "Start of the filter", [["", "1 · Unconditional variance (stationary)"], ["2", "2 · Wide: variance of 10"], ["3", "3 · Diffuse"], ["4", "4 · Fixed point of the Riccati equation"], ["5", "5 · Wide only for the unit roots"]]],
    ["diffuse_filter", "flag", "Diffuse filter for unit roots"],
    ["fast_kalman_filter", "flag", "Fast filter (Chandrasekhar recursions)"],
    ["conditional_likelihood", "flag", "Conditional likelihood without the filter", "", "As many shocks as series, no measurement error."],
    ["heteroskedastic_filter", "flag", "Shock variances that change", "", "Needs a heteroskedastic_shocks block."],
    ["endogenous_prior", "flag", "Endogenous prior of Christiano, Trabandt and Walentin"],
    ["kalman_tol", "num", "Tolerance for a singular forecast error", "1e-10"],
    ["diffuse_kalman_tol", "num", "The same in the diffuse filter", "1e-6"],
    ["use_univariate_filters_if_singularity_is_detected", "pick", "When it is singular", [["", "Change to the univariate filter"], ["0", "Penalty"]]],
    ["use_univariate_smoother_if_singularity_is_detected", "pick", "Smoother when it is singular", [["", "Stop with an error"], ["true", "Change to the univariate smoother"]]],
    ["estimate_initial_states_endogenous_prior", "pick", "States of the first period", [["", "Integrated out"], ["true", "Estimated with the parameters"]]],
    ["rescale_prediction_error_covariance", "flag", "Rescale the forecast error covariance"],
    ["lyapunov", "pick", "Lyapunov equation", [["", "Bartels-Stewart"], ["fixed_point", "Fixed point"], ["doubling", "Doubling"], ["square_root_solver", "Square root"]]],
    ["lyapunov_fixed_point_tol", "num", "Tolerance, fixed point", "1e-10"],
    ["lyapunov_doubling_tol", "num", "Tolerance, doubling", "1e-16"],
    ["solve_algo", "num", "Solver of the steady state", "4"],
    ["dr", "pick", "Solution of the model", [["", "Generalized Schur decomposition"], ["cycle_reduction", "Cycle reduction"], ["logarithmic_reduction", "Logarithmic reduction"]]],
    ["dr_cycle_reduction_tol", "num", "Tolerance of the reduction", "1e-7", "", {when: {dr: ["cycle_reduction"]}}],
    ["dr_cycle_reduction_maxiter", "num", "Most iterations of the reduction", "100", "", {when: {dr: ["cycle_reduction"]}}],
    ["dr_logarithmic_reduction_tol", "num", "Tolerance of the reduction", "1e-12", "", {when: {dr: ["logarithmic_reduction"]}}],
    ["dr_logarithmic_reduction_maxiter", "num", "Most iterations of the reduction", "100", "", {when: {dr: ["logarithmic_reduction"]}}],
    ["qz_zero_threshold", "num", "Zero in the QZ decomposition", "1e-6"]]],
  ["DSGE-VAR", [
    ["dsge_var", "value", "Weight of the DSGE prior", "off", "A number, or the word estimated with dsge_prior_weight in estimated_params."],
    ["dsge_varlag", "num", "Lags of the VAR", "4", "", {when: {dsge_var: true}}]]],
  ["Second and third order (particle filters)", [
    ["order", "pick", "Order of the approximation", [["", "1 · Kalman filter"], ["2", "2 · Nonlinear filter"], ["3", "3 · Nonlinear filter"]], "Orders 2 and 3 are very slow and need measurement errors."],
    ["filter_algorithm", "pick", "Filter", [["", "Sequential importance sampling"], ["apf", "Auxiliary particle filter"], ["gf", "Gaussian filter"], ["gmf", "Gaussian mixture filter"], ["cpf", "Conditional particle filter"], ["nlkf", "Nonlinear Kalman filter"]], "", {when: HIGH}],
    ["number_of_particles", "num", "Particles", "5000", "", {when: HIGH}],
    ["resampling", "pick", "Resampling", [["", "In every period"], ["generic", "When few particles are left"], ["none", "Never"]], "", {when: HIGH}],
    ["resampling_threshold", "num", "Share that counts as few", "0.5", "", {when: HIGH}],
    ["resampling_method", "pick", "Method of resampling", [["", "Kitagawa"], ["stratified", "Stratified"], ["smooth", "Smooth"]], "", {when: HIGH}],
    ["proposal_approximation", "pick", "Approximation of the proposal", [["", "Unscented"], ["cubature", "Cubature"], ["montecarlo", "Monte Carlo"]], "", {when: HIGH}],
    ["distribution_approximation", "pick", "Approximation of the particles", [["", "Unscented"], ["cubature", "Cubature"], ["montecarlo", "Monte Carlo"]], "", {when: HIGH}],
    ["cpf_weights", "pick", "Weights of the conditional filter", [["", "Amisano and Tristani"], ["murrayjonesparslow", "Murray, Jones and Parslow"]], "", {when: HIGH}],
    ["nonlinear_filter_initialization", "pick", "Start of the filter", [["", "1 · First-order solution"], ["2", "2 · Simulated second order"], ["3", "3 · Identity matrix"]], "", {when: HIGH}],
    ["pruning", "flag", "Pruning in the results", "", "", {when: HIGH}],
    [F, "list", "Further settings", "", "For example ('pruning', true).", {when: HIGH}]]]
].map(([title, rows]) => ({title, rows: rows.map(([key, type, label, a, help, more]) => ({key, type, label, choices: Array.isArray(a) ? a : null, usual: Array.isArray(a) ? "" : a || "", help: help || "", ...(more || {})}))}));
const ROWS = GROUPS.flatMap(g => g.rows);

// ---------------------------------------------------------------- the command in the text of the file
const masked = t => t.replace(/\/\*[\s\S]*?\*\/|\/\/[^\n]*|%[^\n]*/g, c => c.replace(/[^\n]/g, " "));
function parts(s) {                    // splits at the commas that stand outside quotes and brackets
  const out = []; let depth = 0, q = "", a = 0;
  for (let i = 0; i < s.length; i++) { const c = s[i]; if (q) { if (c === q) q = ""; continue; } if (c === "'" || c === '"') q = c; else if ("([".includes(c)) depth++; else if (")]".includes(c)) depth--; else if (c === "," && !depth) { out.push(s.slice(a, i)); a = i + 1; } }
  out.push(s.slice(a)); return out.map(x => x.trim()).filter(Boolean);
}
function find(mod) {                   // {from, to: where the options stand, opts: [[name, value or true]]}
  const t = masked(mod), m = /(^|[;\s])estimation\s*(?=[(;\s])/.exec(t); if (!m) return null; const at = m.index + m[0].trimEnd().length; let i = m.index + m[0].length; while (/\s/.test(t[i] || "")) i++;
  if (t[i] !== "(") return {from: at, to: at, opts: []}; let k = i, depth = 0, q = "";
  for (; k < t.length; k++) { const c = t[k]; if (q) { if (c === q) q = ""; continue; } if (c === "'" || c === '"') q = c; else if ("([".includes(c)) depth++; else if (")]".includes(c) && !--depth) break; }
  return {from: at, to: k + 1, opts: parts(t.slice(i + 1, k)).map(x => { const e = /^(\w+)\s*=\s*([\s\S]*)$/.exec(x); return e ? [e[1], e[2].trim()] : [x, true]; })};
}
const bare = v => v === true ? v : String(v).trim().replace(/^(['"])([\s\S]*)\1$/, "$2"), lines = o => { let out = "", w = 0; o.forEach(([k, v], i) => { const s = v === true ? k : `${k}=${v}`; if (i) { out += ","; if (w + s.length > 110) { out += "\n  "; w = 0; } else out += " "; } out += s; w += s.length + 2; }); return out; };
const same = k => k.toLowerCase();
function set(mod, changes) {           // changes: {name: value | true | null}
  const c = find(mod); if (!c) return mod; let o = c.opts.slice();
  for (const [k, v] of Object.entries(changes)) { const i = o.findIndex(x => same(x[0]) === same(k)); if (v === null || v === undefined || v === "") { if (i >= 0) o.splice(i, 1); } else if (i >= 0) o[i] = [o[i][0], v]; else o.push([k, v]); }
  return mod.slice(0, c.from) + (o.length ? `(${lines(o)})` : "") + mod.slice(c.to);
}
const pairs = v => { const p = parts(String(v || "").trim().replace(/^\(|\)$/g, "")), out = []; for (let i = 0; i + 1 < p.length; i += 2) out.push([bare(p[i]), p[i + 1]]); return out; };
const read = (opts, k) => { const x = opts.find(o => same(o[0]) === same(k)); return x ? x[1] : null; };
function valueOf(r, opts) {
  if (r.type === "one") return (r.choices.find(([v]) => v && read(opts, v)) || [""])[0]; const v = r.of ? (pairs(read(opts, r.of)).find(p => p[0] === r.key) || [])[1] ?? null : read(opts, r.key);
  if (v === null) return r.type === "flag" ? false : ""; if (r.type === "flag") return true; if (r.type === "value" && v === true) return r.key === "dsge_var" ? "estimated" : "0.33"; const b = bare(v); return r.choices && !r.choices.some(c => c[0] === b) && r.choices[0][1].startsWith(b + " ") ? "" : b;
}
const NUMBER = /^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$|^Inf$/i;
/* the change of one setting as changes of the command, or an error in words */
function change(r, v, opts) {
  v = typeof v === "string" ? v.trim().replace(/[−–]/g, "-") : v; const drop = Object.fromEntries((v ? r.drop || [] : ROWS.filter(x => x.when && x.when[r.key] === true).map(x => x.key)).map(k => [k, null]));
  if (r.type === "flag") return {[r.key]: v ? true : null}; if (r.type === "one") return Object.fromEntries(r.choices.filter(c => c[0]).map(([k]) => [k, k === v ? true : null]));
  if (v && r.type === "value" && r.key === "dsge_var" && /^estimated$/i.test(v)) return {[r.key]: true};
  if (v && (r.type === "num" || r.type === "value") && !NUMBER.test(v)) return {error: `${r.label}: write a number.`};
  if (v && r.type === "text" && !/^[\w\s.,:+\-()[\]]+$/.test(v) || v && r.type === "list" && !/^\(?[\w\s.,:+\-'"[\]]+\)?$/.test(v)) return {error: `${r.label}: this cannot be written into the command.`};
  if (r.of) { const p = pairs(read(opts, r.of)).filter(x => x[0] !== r.key); if (v) p.push([r.key, r.type === "word" ? `'${v}'` : v]); return {[r.of]: p.length ? `(${p.map(([k, x]) => `'${k}', ${x}`).join(", ")})` : null}; }
  if (v && r.key === "irf_shocks") v = `(${v.replace(/[()]/g, "").trim()})`; if (v && r.type === "list") v = `(${v.replace(/^\(|\)$/g, "").trim()})`;
  return {[r.key]: v ? r.type === "word" ? `'${v}'` : v : null, ...drop};
}

// ---------------------------------------------------------------- the form
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
function mount(box, {mod, write, open}) {
  let drawn = null;
  box.innerHTML = `<div class="eo-top"><b>All options of the estimation command</b><input type="search" id="eo-find" placeholder="Find an option" aria-label="Find an option" autocomplete="off"></div>
<p class="hint">Every choice is written into the command in the file. Empty fields use the value of Dynare, shown in grey.</p><p class="error" id="eo-err" role="alert" hidden></p>${GROUPS.map((g, i) => `<details class="rx" data-g="${i}"><summary>${esc(g.title)} <span class="hint" data-n></span></summary><div class="eo-grid">${g.rows.map(r => { const k = ROWS.indexOf(r), id = "eo-" + k, tip = `<code>${esc(r.type === "one" ? "consider_…" : r.key)}</code>${r.help ? ` <span class="hint">${esc(r.help)}</span>` : ""}`; return r.type === "flag" ? `<label class="eo-flag" data-r="${k}"><input type="checkbox" id="${id}"><span>${esc(r.label)}<small>${tip}</small></span></label>` : `<label data-r="${k}">${esc(r.label)}${r.choices ? `<select id="${id}">${r.choices.map(([v, t]) => `<option value="${esc(v)}">${esc(t)}</option>`).join("")}</select>` : `<input type="text" id="${id}" autocomplete="off" spellcheck="false" placeholder="${esc(r.usual)}">`}<small>${tip}</small></label>`; }).join("")}</div></details>`).join("")}<pre class="eo-cmd" id="eo-cmd" tabindex="0" aria-label="The estimation command"></pre>`;
  const el = r => box.querySelector("#eo-" + ROWS.indexOf(r)), err = box.querySelector("#eo-err"), search = box.querySelector("#eo-find");
  function paint() {
    const text = mod(), c = find(text); box.hidden = !c; if (!c) { drawn = null; return; } const now = text.slice(c.from, c.to); if (now === drawn) return; drawn = now;
    ROWS.forEach(r => { const e = el(r), v = valueOf(r, c.opts); if (r.type === "flag") e.checked = !!v; else if (r.choices && v && ![...e.options].some(o => o.value === v)) { e.add(new Option(v, v)); e.value = v; } else if (document.activeElement !== e || e.tagName === "SELECT") e.value = v; });
    const at = Object.fromEntries(ROWS.filter(r => !r.of).map(r => [r.key, valueOf(r, c.opts)])); ROWS.forEach(r => { if (r.when) box.querySelector(`[data-r="${ROWS.indexOf(r)}"]`).hidden = !Object.entries(r.when).every(([k, list]) => list === true ? at[k] !== "" : list.includes(at[k])); });
    box.querySelectorAll("[data-g]").forEach(d => { const n = GROUPS[+d.dataset.g].rows.filter(r => { const v = valueOf(r, c.opts); return v !== "" && v !== false; }).length; d.querySelector("[data-n]").textContent = n ? `${n} set` : ""; });
    box.querySelector("#eo-cmd").textContent = "estimation" + now + ";"; if (search.value) filter();
  }
  function filter() {
    const q = search.value.trim().toLowerCase(); box.querySelectorAll("[data-g]").forEach(d => { let any = false; d.querySelectorAll("[data-r]").forEach(l => { const hit = !q || q.split(/\s+/).every(w => l.textContent.toLowerCase().includes(w)); l.style.display = hit ? "" : "none"; any = any || hit && !l.hidden; }); d.hidden = !any; if (q) d.open = any; });
  }
  search.oninput = () => { filter(); if (!search.value) box.querySelectorAll("[data-g]").forEach(d => { d.open = false; }); };
  ROWS.forEach(r => { el(r).onchange = e => { const c = find(mod()); if (!c) return; const q = change(r, r.type === "flag" ? e.target.checked : e.target.value, c.opts); err.hidden = !q.error; if (q.error) { err.textContent = q.error; return; } write(set(mod(), q)); drawn = null; e.target.blur && r.type !== "flag" && !r.choices && e.target.blur(); paint(); if (open) open(r); }; });
  paint(); return {paint};
}
return {GROUPS, ROWS, find, set, change, valueOf, mount};
})();
if (typeof module !== "undefined") module.exports = OESEstimation;
