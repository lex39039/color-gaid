"""Конфигурация проекта «Color Gaid»: токен бота, оплата и ссылки Mini App."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# Загружаем переменные из .env, лежащего рядом с config.py.
# override=True — .env важнее переменных, уже экспортированных в окружение.
load_dotenv(BASE_DIR / ".env", override=True)

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

if not BOT_TOKEN:
    raise RuntimeError(
        "BOT_TOKEN не найден. Проверьте файл .env в папке проекта "
        "(строка вида BOT_TOKEN=123456:ABC...)."
    )

# ID админа, которому приходят заявки и уведомления об оплатах
ADMIN_ID = int(os.getenv("ADMIN_ID", "0") or 0)

# Токен платёжного провайдера (из @BotFather /payment).
# Если пустой — бот показывает кнопку «Тестовая оплата 270 ₽ (демо)».
PAYMENT_PROVIDER_TOKEN = os.getenv("PAYMENT_PROVIDER_TOKEN", "").strip()

# Ссылки на Mini App (GitHub Pages)
WEBAPP_FREE_URL = os.getenv("WEBAPP_FREE_URL", "").strip() or "https://lex39039.github.io/color-gaid/"
WEBAPP_PRO_URL = os.getenv("WEBAPP_PRO_URL", "").strip() or "https://lex39039.github.io/color-gaid/pro.html"

# Цена гайда в RUB
PRICE_RUB = 270
CURRENCY = "RUB"

# Путь к фото приветствия (если файл есть — отправляем к сообщению)
HERO_IMAGE_PATH = BASE_DIR / "images" / "hero-girl.jpg"
