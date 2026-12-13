// Two exhaustive outcomes with a proportional margin adjustment.
function implied(input, format) {
  const value = Number(input);
  if (!Number.isFinite(value) || value === 0) return null;
  if (format === "decimal")
    return value > 1 && value <= 10001 ? 1 / value : null;
  if (Math.abs(value) < 100 || Math.abs(value) > 1000000) return null;
  return value < 0 ? -value / (100 - value) : 100 / (100 + value);
}

function probabilityLab() {
  return `<article class="prob">
    <small>TWO OUTCOMES · MANUAL INPUT</small><h2>How much margin is in the price?</h2>
    <p>Enter both sides of the same market at the same time. The starting numbers are an example.</p>
    <div class="prices"><label>Format<select id="format"><option value="american">American</option><option value="decimal">Decimal</option></select></label>
    <label>Side A<input id="sideA" type="number" step="any" value="-150"></label>
    <label>Side B<input id="sideB" type="number" step="any" value="130"></label></div>
    <div id="probResults" role="status" aria-live="polite"></div>
    <details><summary>How the calculation works</summary>
    <p>Decimal implied probability is 1 divided by the price. For negative American odds, divide the absolute price by that price plus 100. For positive odds, divide 100 by the price plus 100.</p>
    <p>Subtract 100% from the combined probabilities to get the overround. Dividing each probability by their sum removes the margin proportionally. Other adjustments can produce different estimates. This calculation cannot establish true win chances or a profitable strategy.</p>
    <p>Use only for two mutually exclusive, exhaustive outcomes. Exclude three-way markets and markets that can push.</p></details></article>`;
}
function priceUpdate() {
  const mode = $("format").value;
  const [a, b] = ["sideA", "sideB"].map((k) => implied($(k).value, mode));
  const el = $("probResults");
  if (a === null || b === null) {
    el.textContent =
      mode === "decimal"
        ? "Enter decimal prices above 1 and up to 10,001."
        : "Enter both prices with absolute values between 100 and 1,000,000.";
    return;
  }
  const total = a + b,
    fair = a / total;
  const pc = (n) => (100 * n).toFixed(2) + "%";
  el.innerHTML = `<div class="metric"><b>${pc(fair)}</b>Adjusted probability<b>${pc(1 - fair)}</b></div>
    <div class="split" aria-hidden="true"><div style="width:${fair * 100}%"></div></div>
    <p>Side A and Side B after proportional adjustment</p>
    <div class="scroll"><table><thead><tr><th>Outcome</th><th>Implied</th><th>Adjusted</th></tr></thead>
    <tbody>${[a, b].map((x, i) => `<tr><th>Side ${i ? "B" : "A"}</th><td>${pc(x)}</td><td>${pc(x / total)}</td></tr>`).join("")}</tbody></table></div>
    <div class="finding">Combined probability <b>${pc(total)}</b> · Overround <b>${pc(total - 1)}</b></div>
    <p>${total < 1 ? "The total is below 100%. Check the market rules, timestamps and prices." : "These are price-based estimates. They do not predict the outcome."}</p>`;
}
document.addEventListener("input", (e) => {
  if (e.target.id === "format") {
    const dec = e.target.value === "decimal";
    for (const k of ["sideA", "sideB"]) {
      const p = implied($(k).value, dec ? "american" : "decimal");
      $(k).value =
        p === null
          ? ""
          : Number(
              (dec
                ? 1 / p
                : p >= 0.5
                  ? (-100 * p) / (1 - p)
                  : (100 * (1 - p)) / p
              ).toFixed(8),
            );
    }
  }
  if (["format", "sideA", "sideB"].includes(e.target.id)) priceUpdate();
});
