/* A small drawing in the header: a time series, then its forecast with an uncertainty band. */
(() => {
const box = document.querySelector(".hero-layout"); if (!box) return;
const y = [96, 88, 101, 79, 86, 62, 75, 68, 91, 72, 57, 70, 49, 61, 44, 58, 52, 38, 55, 47, 60], x = i => 8 + i * 9.2;
const f = [60, 54, 50, 47, 45, 44, 43, 42.5, 42], fx = i => x(20) + i * 12.5, L = (X, v) => v.map((q, i) => `${i ? "L" : "M"}${X(i).toFixed(1)} ${q}`).join("");
const fan = L(fx, f.map((q, i) => q - 11 * Math.sqrt(i))) + f.map((q, i) => `L${fx(i).toFixed(1)} ${q + 11 * Math.sqrt(i)}`).reverse().join("") + "Z";
box.insertAdjacentHTML("beforeend", `<svg class="ot-chart" viewBox="0 0 300 140" aria-hidden="true"><path class="fan" d="${fan}"/><path class="data" pathLength="1" d="${L(x, y)}"/><path class="fc" pathLength="1" d="${L(fx, f)}"/><text x="8" y="132" fill="#5ee6d6">Data</text><text x="${x(20)}" y="132" fill="#ffb454">Forecast</text></svg>`);
})();
