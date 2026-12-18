/* ============================================================
   Smart Images — JS-модуль умной подгонки любых фото.
   Использование в разметке:
     <div class="smart-media" data-smart-img
          data-src="images/hero-girl.jpg"
          data-alt="Девушка с роскошными волосами"
          data-position="center 20%"></div>
   Модуль сам:
     - создаёт <img> с loading="lazy" и decoding="async"
     - ставит object-fit: cover и фокус на верхней части (center 20%)
     - плавно проявляет фото после загрузки (класс is-loaded)
     - при отсутствии файла включает fallback-градиент (класс is-error)
   ============================================================ */
(function () {
  "use strict";

  var DEFAULT_POSITION = "center 20%";

  function buildFallback(el) {
    if (el.querySelector(".smart-media__fallback")) return;
    var fb = document.createElement("div");
    fb.className = "smart-media__fallback";
    var label = el.getAttribute("data-fallback") || "Фото скоро появится";
    var hint = el.getAttribute("data-fallback-hint") || "";
    fb.innerHTML =
      "<div>" + label + (hint ? "<small>" + hint + "</small>" : "") + "</div>";
    el.appendChild(fb);
  }

  function enhance(el) {
    if (el.dataset.smartReady === "1") return;
    el.dataset.smartReady = "1";

    var src = el.getAttribute("data-src") || "";
    var alt = el.getAttribute("data-alt") || "";
    var position = el.getAttribute("data-position") || DEFAULT_POSITION;

    buildFallback(el);

    if (!src) {
      el.classList.add("is-error");
      return;
    }

    var img = new Image();
    img.className = "smart-media__img";
    img.alt = alt;
    img.loading = "lazy";
    img.decoding = "async";
    img.draggable = false;
    img.style.objectFit = "cover";
    img.style.objectPosition = position;

    img.addEventListener("load", function () {
      el.classList.remove("is-error");
      el.classList.add("is-loaded");
    });

    img.addEventListener("error", function () {
      el.classList.remove("is-loaded");
      el.classList.add("is-error");
      img.remove();
    });

    /* Если файл отсутствует или сервер «висит» — через 4 секунды
       показываем готовый fallback-фон и не ждём дальше. */
    var failTimer = setTimeout(function () {
      if (!el.classList.contains("is-loaded")) {
        el.classList.add("is-error");
        img.remove();
      }
    }, 4000);

    img.addEventListener("load", function () { clearTimeout(failTimer); });

    img.src = src;
    el.appendChild(img);
  }

  function initSmartImages(root) {
    var scope = root || document;
    var nodes = scope.querySelectorAll("[data-smart-img]");
    for (var i = 0; i < nodes.length; i++) enhance(nodes[i]);
  }

  window.SmartImages = {
    init: initSmartImages,
    refresh: initSmartImages,
    DEFAULT_POSITION: DEFAULT_POSITION
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () {
      initSmartImages(document);
    });
  } else {
    initSmartImages(document);
  }
})();
