/* ============================================================
   COLOR GAID — ядро Telegram Mini App.
   - инициализация Telegram WebApp (ready/expand)
   - адаптация под тему (светлая/тёмная) и высоту экрана
   - тосты, кнопка покупки (openInvoice / sendData), лист ожидания
   ============================================================ */
(function () {
  "use strict";

  /* Telegram-скрипт подключён с defer — он выполняется ПОСЛЕ разбора DOM.
     Поэтому читаем window.Telegram лениво (в DOMContentLoaded), а не сразу. */
  var tg = null;

  /* Настройки оплаты.
     INVOICE_LINK — ссылка-инвойс Telegram (t.me/$... или https://t.me/invoice/...).
     Пока пусто: кнопка отправляет команду в бот (sendData) для оплаты.
     Когда будете готовы подключить invoice — просто вставьте ссылку сюда. */
  var APP_CONFIG = {
    invoiceLink: "",
    price: 270,
    buyAction: "buy_guide",
    product: "color_gaid_pro",
    /* Диплинк в бота для оплаты. При переходе из браузера (шапка профиля
       в Instagram) кнопка покупки сразу отправляет человека в бот:
       https://t.me/color_gaid_bot?start=buy — там его встречает счёт на 270 ₽. */
    botDeepLinkBuy: "https://t.me/color_gaid_bot?start=buy"
  };

  function applyTheme() {
    var scheme = "light";
    if (tg && tg.colorScheme === "dark") scheme = "dark";
    document.documentElement.setAttribute("data-theme", scheme);

    var bg = scheme === "dark" ? "#171513" : "#FAF4EC";
    try {
      if (tg) {
        if (tg.setHeaderColor) tg.setHeaderColor(bg);
        if (tg.setBackgroundColor) tg.setBackgroundColor(bg);
      }
    } catch (e) { /* старые клиенты Telegram */ }
  }

  function applyViewport() {
    var h = window.innerHeight;
    if (tg && tg.viewportStableHeight) h = tg.viewportStableHeight;
    document.documentElement.style.setProperty("--app-height", h + "px");
  }

  function initTelegram() {
    tg = (window.Telegram && window.Telegram.WebApp) || null;
    if (!tg) {
      applyTheme();
      applyViewport();
      return;
    }
    try { tg.ready(); } catch (e) {}
    try { tg.expand(); } catch (e) {}
    try { if (tg.disableVerticalSwipes) tg.disableVerticalSwipes(); } catch (e) {}
    applyTheme();
    applyViewport();
    try {
      tg.onEvent("themeChanged", applyTheme);
      tg.onEvent("viewportChanged", applyViewport);
    } catch (e) {}
  }

  /* --- Тосты --- */
  var toastTimer = null;
  function toast(message) {
    var el = document.getElementById("toast");
    if (!el) {
      el = document.createElement("div");
      el.id = "toast";
      el.className = "toast";
      el.setAttribute("role", "status");
      document.body.appendChild(el);
    }
    el.textContent = message;
    el.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      el.classList.remove("is-visible");
    }, 2800);
  }

  /* --- Отправка события в бота --- */
  function sendToBot(payload) {
    if (tg && typeof tg.sendData === "function") {
      try {
        tg.sendData(JSON.stringify(payload));
        return true;
      } catch (e) {}
    }
    return false;
  }

  /* --- Покупка полного гайда --- */
  function buyPro() {
    if (tg && APP_CONFIG.invoiceLink && typeof tg.openInvoice === "function") {
      try {
        tg.openInvoice(APP_CONFIG.invoiceLink, function (status) {
          if (status === "paid") {
            toast("Оплата прошла! Открываем полный гайд…");
            setTimeout(function () {
              window.location.href = "pro.html";
            }, 900);
          } else if (status === "failed") {
            toast("Оплата не прошла. Попробуйте ещё раз.");
          } else if (status === "cancelled") {
            toast("Оплата отменена.");
          }
        });
        return;
      } catch (e) {}
    }

    var ok = sendToBot({
      action: APP_CONFIG.buyAction,
      product: APP_CONFIG.product,
      price: APP_CONFIG.price
    });

    if (ok) {
      toast("Открываем оплату…");
      return;
    }

    /* Вне Telegram (браузер, переход из Instagram) — мгновенно
       перенаправляем в бота на оплату через диплинк. */
    window.location.href = APP_CONFIG.botDeepLinkBuy;
  }

  /* --- Лист ожидания --- */
  function joinWaitlist(btn) {
    var ok = sendToBot({ action: "waitlist", product: APP_CONFIG.product });
    if (btn) {
      btn.classList.add("is-done");
      btn.textContent = "✓ Вы в листе ожидания";
      btn.disabled = true;
    }
    if (ok) {
      toast("Вы в листе ожидания! Мы напишем вам первыми.");
    } else {
      try {
        localStorage.setItem("color_gaid_waitlist", "1");
      } catch (e) {}
      toast("Вы в листе ожидания! Мы напишем вам первыми.");
    }
  }

  window.ColorGaid = {
    tg: tg,
    config: APP_CONFIG,
    toast: toast,
    sendToBot: sendToBot,
    buyPro: buyPro,
    joinWaitlist: joinWaitlist
  };

  document.addEventListener("DOMContentLoaded", function () {
    initTelegram();

    var buyButtons = document.querySelectorAll("[data-action='buy']");
    for (var i = 0; i < buyButtons.length; i++) {
      buyButtons[i].addEventListener("click", function (ev) {
        ev.preventDefault();
        buyPro();
      });
    }

    var wlButtons = document.querySelectorAll("[data-action='waitlist']");
    for (var j = 0; j < wlButtons.length; j++) {
      wlButtons[j].addEventListener("click", function (ev) {
        ev.preventDefault();
        joinWaitlist(this);
      });
    }
  });
})();
