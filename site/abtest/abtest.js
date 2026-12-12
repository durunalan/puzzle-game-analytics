/* Sample size calculator for duruunalan.com/abtest/ (two proportions, two sided test).
   Same formula as python/21_ab_guide.py: n = ((za*sqrt(2*pbar*(1-pbar)) + zb*sqrt(p1*(1-p1)+p2*(1-p2))) / d)^2
   No tracking, no network: everything runs in the browser. */
(function () {
  "use strict";
  var form = document.getElementById("calc");
  if (!form) return;
  var lang = form.getAttribute("data-lang") || "en";
  var Z_ALPHA = { "0.05": 1.959963984540054, "0.01": 2.5758293035489004 };
  var Z_POWER = { "0.8": 0.8416212335729143, "0.9": 1.2815515655446004 };
  var fmt = new Intl.NumberFormat(lang === "tr" ? "tr-TR" : "en-GB", { maximumFractionDigits: 0 });
  var $ = function (id) { return document.getElementById(id); };

  function read(id) {
    var s = String($(id).value || "").trim().replace(/\s/g, "");
    if (lang === "tr") s = s.replace(/\./g, "").replace(",", ".");
    else s = s.replace(/,/g, "");
    return s === "" ? NaN : Number(s);
  }

  function nPerArm(p1, d, alpha, power) {
    var p2 = p1 - d;
    var pbar = (p1 + p2) / 2;
    var za = Z_ALPHA[alpha], zb = Z_POWER[power];
    var top = za * Math.sqrt(2 * pbar * (1 - pbar)) + zb * Math.sqrt(p1 * (1 - p1) + p2 * (1 - p2));
    return Math.ceil(Math.pow(top / d, 2));
  }

  function update() {
    var base = read("c-base") / 100;
    var d = Math.abs(read("c-mde")) / 100;
    var daily = read("c-daily");
    var ok = base > 0 && base < 1 && d > 0 && base - d > 0;
    $("c-bad").hidden = ok;
    $("c-bad").textContent = ok ? "" : form.getAttribute("data-bad");
    if (!ok) return;
    var n = nPerArm(base, d, $("c-alpha").value, $("c-power").value);
    $("c-per").textContent = fmt.format(n);
    $("c-total").textContent = fmt.format(2 * n);
    var showDays = daily > 0;
    $("c-days-row").hidden = !showDays;
    if (showDays) $("c-days").textContent = fmt.format(Math.ceil((2 * n) / daily));
  }

  form.addEventListener("input", update);
  form.addEventListener("change", update);
  form.addEventListener("submit", function (e) { e.preventDefault(); });
  update();
})();
