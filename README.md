# Color Gaid — Telegram Mini App (гайд по домашнему окрашиванию)

Чистая статическая архитектура (HTML + CSS + JS, без сборки) — готова к деплою
на GitHub Pages в репозиторий lex39039/color-gaid.

## Структура

- index.html — Страница 1: бесплатный гайд-магнит (5 ошибок + продажа)
- pro.html — Страница 2: платный гайд «Система из 3 шагов»
- css/style.css — основные стили (премиум-бьюти, тема Telegram, адаптив)
- css/smart-images.css — модуль умной подгонки любых фото (cover + center 20%)
- js/smart-images.js — автоподгонка изображений, плавная загрузка, fallback
- js/app.js — Telegram WebApp init, тема, высота, оплата, лист ожидания
- js/pro.js — самодиагностика и калькулятор смешивания на pro.html
- images/ — фото (см. images/README.txt)
- docs/ — PDF-бонусы (см. docs/README.txt)

## Что положить в images/

- hero-girl.jpg — фон первого экрана index.html
- pro-banner.jpg — шапка-баннер pro.html

Любые пропорции и размеры допустимы: модуль сам кадрирует с фокусом на верхней части.

## Что положить в docs/

- file1.pdf — Форма самодиагностики волос
- file2.pdf — Таблица выбора окислителя и пропорций
- file3.pdf — Шаблон плана поддержания цвета на 3 месяца
- file4.pdf — Чек-лист «Перед окрашиванием профкрасителем»
- bonus.pdf — VIP-бонус: «Уход за окрашенными волосами: 12 средств…»

## Telegram-интеграция

- Кнопки покупки (data-action="buy") вызывают ColorGaid.buyPro():
  - если в js/app.js в APP_CONFIG.invoiceLink вставить ссылку инвойса — откроется tg.openInvoice;
  - иначе отправляется tg.sendData({action:"buy_guide", product:"color_gaid_pro", price:270}).
- Кнопка листа ожидания отправляет tg.sendData({action:"waitlist"}).
- Вне Telegram (браузер) показываются понятные тосты.
- Секретная кнопка в футере index.html («Тест: открыть платный гайд») ведёт на pro.html.

## Деплой на GitHub Pages

1. Создать репозиторий lex39039/color-gaid.
2. Запушить содержимое этой папки в ветку main.
3. Settings → Pages → Deploy from branch → main / root.
4. В @BotFather указать URL Mini App: https://lex39039.github.io/color-gaid/
