/* A drawing of impulse responses in the header: output, inflation, interest rate and consumption after a shock. */
(() => {
const hero = document.querySelector(".hero"), box = hero && hero.querySelector(".lead"); if (!box) return;
const line = f => Array.from({length: 81}, (_, i) => { const t = i / 4; return `${i ? "L" : "M"}${(20 + i * 7).toFixed(1)} ${(130 - 90 * f(t)).toFixed(1)}`; }).join("");
const L = [["#ffb454", "Output", t => 1.05 * t / 3 * Math.exp(1 - t / 3)], ["#ff8a7a", "Inflation", t => -.55 * Math.exp(-t / 4) * Math.cos(t / 4)], ["#5ee6d6", "Interest rate", t => -.8 * t / 2 * Math.exp(1 - t / 2) * .7], ["#c4adff", "Consumption", t => .7 * t / 6 * Math.exp(1 - t / 6)]];
const s = `<svg class="mk-irf" viewBox="0 0 600 250" preserveAspectRatio="none" aria-hidden="true"><line x1="20" y1="130" x2="580" y2="130"/>${L.map(([c, , f]) => `<path pathLength="1" stroke="${c}" d="${line(f)}"/>`).join("")}${L.map(([c, n], i) => `<text x="${20 + i * 145}" y="244" fill="${c}">${n}</text>`).join("")}</svg>`;
if (matchMedia("(max-width:900px)").matches) hero.querySelector(".cta").insertAdjacentHTML("afterend", s); else hero.insertAdjacentHTML("afterbegin", s);
})();
