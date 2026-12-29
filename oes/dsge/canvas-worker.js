// Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
/* Model Canvas: the instant solver in a background thread. In: {job, mod}. Out: {job, ms, result}. */
importScripts("canvas-solver.js" + self.location.search);
onmessage = e => { const t = performance.now(), result = OESCanvasSolver.run(e.data.mod); postMessage({job: e.data.job, ms: performance.now() - t, result}); };
