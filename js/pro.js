/* ============================================================
   COLOR GAID — интерактив платного гайда:
   - самодиагностика волос (УГТ, пористость, повреждение)
   - калькулятор пропорций красителя и окислителя
   ============================================================ */
(function () {
  "use strict";

  /* ---------- Самодиагностика ---------- */
  function initDiagnostics() {
    var box = document.getElementById("diag");
    if (!box) return;

    var state = { ugt: null, porosity: null, damage: null };
    try {
      var saved = JSON.parse(localStorage.getItem("color_gaid_diag") || "null");
      if (saved) state = saved;
    } catch (e) {}

    var result = document.getElementById("diag-result");

    function renderResult() {
      if (!result) return;
      var parts = [];
      if (state.ugt) parts.push("УГТ: <b>" + state.ugt + "</b>");
      if (state.porosity) parts.push("Пористость: <b>" + state.porosity + "</b>");
      if (state.damage) parts.push("Повреждение: <b>" + state.damage + "</b>");

      if (!parts.length) {
        result.innerHTML = "";
        return;
      }

      var advice = [];
      if (state.damage === "сильное") {
        advice.push("При сильном повреждении — только тонирование на низком % окислителя (1,5–3%), без осветления.");
      }
      if (state.porosity === "высокая") {
        advice.push("Пористую длину окрашивайте позже корней: пигмент впитывается неравномерно.");
      }
      if (state.ugt) {
        var ugtNum = parseInt(state.ugt, 10);
        if (ugtNum >= 8) {
          advice.push("База светлая — следите за желтизной: пепельные нюансы на жёлтом могут уйти в зелень.");
        } else if (ugtNum <= 4) {
          advice.push("База тёмная — русые и пепельные оттенки без осветления уйдут в рыжину или темный тон.");
        }
      }
      if (!advice.length) advice.push("Параметры в норме — можно подбирать формулу по таблице окислителей.");

      result.innerHTML =
        "Ваши параметры: " + parts.join(" · ") + ".<br>" +
        "<b>Рекомендация:</b> " + advice.join(" ");
    }

    function activate(group, value, btn) {
      state[group] = value;
      var siblings = box.querySelectorAll("[data-diag-group='" + group + "']");
      for (var i = 0; i < siblings.length; i++) siblings[i].classList.remove("is-active");
      if (btn) btn.classList.add("is-active");
      try { localStorage.setItem("color_gaid_diag", JSON.stringify(state)); } catch (e) {}
      renderResult();
    }

    var buttons = box.querySelectorAll("[data-diag-group]");
    for (var i = 0; i < buttons.length; i++) {
      (function (btn) {
        var group = btn.getAttribute("data-diag-group");
        var value = btn.getAttribute("data-diag-value");
        if (state[group] === value) btn.classList.add("is-active");
        btn.addEventListener("click", function () {
          activate(group, value, btn);
        });
      })(buttons[i]);
    }

    renderResult();
  }

  /* ---------- Калькулятор смешивания ---------- */
  function initCalculator() {
    var box = document.getElementById("calc");
    if (!box) return;

    var LENGTHS = {
      short:  { label: "до подбородка", min: 30, max: 40 },
      medium: { label: "до плеч",       min: 50, max: 60 },
      long:   { label: "ниже плеч",     min: 70, max: 100 }
    };

    var state = { length: "medium", ratio: "1:1" };

    var outPaint = document.getElementById("calc-paint");
    var outOx = document.getElementById("calc-ox");
    var outOxNote = document.getElementById("calc-ox-note");
    var outTotal = document.getElementById("calc-total");

    function render() {
      var len = LENGTHS[state.length] || LENGTHS.medium;
      var k = state.ratio === "1:1,5" ? 1.5 : 1;

      var pMin = len.min;
      var pMax = len.max;
      var oMin = Math.round(pMin * k);
      var oMax = Math.round(pMax * k);

      if (outPaint) outPaint.textContent = pMin + "–" + pMax + " г";
      if (outOx) outOx.textContent = oMin + "–" + oMax + " г";
      if (outOxNote) outOxNote.textContent = "пропорция " + state.ratio;
      if (outTotal) {
        outTotal.textContent = (pMin + oMin) + "–" + (pMax + oMax) + " г";
      }
    }

    function bind(selector, key, attr) {
      var nodes = box.querySelectorAll(selector);
      for (var i = 0; i < nodes.length; i++) {
        (function (node) {
          if (node.getAttribute(attr) === state[key]) node.classList.add("is-active");
          node.addEventListener("click", function () {
            state[key] = node.getAttribute(attr);
            for (var j = 0; j < nodes.length; j++) nodes[j].classList.remove("is-active");
            node.classList.add("is-active");
            render();
          });
        })(nodes[i]);
      }
    }

    bind("[data-calc-length]", "length", "data-calc-length");
    bind("[data-calc-ratio]", "ratio", "data-calc-ratio");
    render();
  }

  document.addEventListener("DOMContentLoaded", function () {
    initDiagnostics();
    initCalculator();
  });
})();
