"""Telegram-бот «Color Gaid» (aiogram 3.x).

Продажа платного гайда «Домашнее окрашивание профкрасителем» за 270 ₽.
- /start            — приветствие + бесплатный гайд + покупка
- /start buy        — диплинк с сайта/Instagram: сразу счёт на оплату
- pre_checkout / successful_payment — обработка оплаты и уведомление админа
- web_app_data      — заявки из Mini App (лист ожидания)
- текст             — пересылка вопросов админу
"""

import asyncio
import logging
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.types import MenuButtonDefault
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
)
from aiogram.types import WebAppInfo
from aiogram import Router

import config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("color-gaid")

router = Router()


# --- Тексты -----------------------------------------------------------------

TEXT_WELCOME = (
    "Добро пожаловать в Color Gaid! 💇‍♀️\n"
    "Система колориста для идеального домашнего окрашивания:\n"
    "• бесплатный гайд — 5 фатальных ошибок, которые портят цвет;\n"
    "• полный платный гайд (270 ₽) — всё, чтобы покраситься дома как в салоне: "
    "диагностика волос, умный калькулятор формул и окислителя + 5 готовых PDF-инструкций и чек-листов.\n"
    "💬 Есть вопрос? Просто напишите его сюда в чат — мы на связи!\n\n"
    "Выберите, что открыть:"
)

TEXT_BUY_INTRO = (
    "💎 <b>Полный гайд «Домашнее окрашивание профессиональным "
    "красителем: система из 3 шагов»</b>\n\n"
    "Диагностика волос → выбор красителя и окислителя → точные "
    "пропорции → техника окрашивания → уход и сохранение цвета.\n\n"
    "Стоимость: <b>270 ₽</b>. Оплата — через Telegram."
)

TEXT_DEMO_NOTE = (
    "⚠️ Платёжный провайдер пока не подключён (PAYMENT_PROVIDER_TOKEN "
    "пуст в .env). Ниже — кнопка <b>тестовой оплаты</b> для проверки "
    "выдачи доступа. Впишите токен в .env, чтобы получать настоящие платежи."
)

TEXT_PAID = (
    "🎉 <b>Оплата прошла! Поздравляем с покупкой!</b>\n\n"
    "Ваш полный гайд «Система из 3 шагов» открыт. Нажмите кнопку ниже, "
    "чтобы начать:\n\n"
    "✦ Шаг 1 — диагностика волос и УГТ\n"
    "✦ Шаг 2 — формула: краситель + окислитель + пропорции\n"
    "✦ Шаг 3 — техника окрашивания и сохранение цвета\n\n"
    "Бонусные PDF-материалы — в конце гайда."
)

TEXT_MESSAGE_SENT = (
    "Спасибо! Передал ваше сообщение автору гайда, скоро ответим 💌"
)

TEXT_WAITLIST_ADMIN = (
    "📝 <b>Новая заявка в лист ожидания курса!</b>\n\n"
    "{user_line}\n"
    "Действие: {action}"
)

TEXT_ORDER_ADMIN = (
    "💰 <b>Новый заказ — полный гайд за 270 ₽!</b>\n\n"
    "{user_line}\n"
    "Сумма: <b>270 ₽</b>\n"
    "Статус: {status}"
)

TEXT_QUESTION_ADMIN = (
    "✉️ <b>Вопрос автору гайда</b>\n\n"
    "{user_line}\n\n"
    "{text}"
)


# --- Клавиатуры --------------------------------------------------------------

def welcome_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="📖 Открыть бесплатный гайд",
            web_app=WebAppInfo(url=config.WEBAPP_FREE_URL),
        )],
        [InlineKeyboardButton(
            text="💎 Купить полный гайд — 270 ₽",
            callback_data="buy",
        )],
    ])


def buy_kb() -> InlineKeyboardMarkup:
    rows = []
    if config.PAYMENT_PROVIDER_TOKEN:
        rows.append([InlineKeyboardButton(
            text=f"💳 Оплатить 270 ₽",
            callback_data="pay_invoice",
        )])
    else:
        rows.append([InlineKeyboardButton(
            text="🧪 Тестовая оплата 270 ₽ (демо)",
            callback_data="pay_demo",
        )])
    rows.append([InlineKeyboardButton(
        text="← Назад в меню",
        callback_data="back_menu",
    )])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def paid_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="💎 Открыть полный гайд",
            web_app=WebAppInfo(url=config.WEBAPP_PRO_URL),
        )],
    ])


# --- Утилиты ------------------------------------------------------------------

def user_line(user) -> str:
    name = user.full_name or "—"
    username = f"@{user.username}" if user.username else "без username"
    return f"Имя: {name}\nUsername: {username}\nID: <code>{user.id}</code>"


async def notify_admin(bot: Bot, text: str) -> None:
    """Отправка уведомления админу (без падения бота, если админ недоступен)."""
    if not config.ADMIN_ID:
        return
    try:
        await bot.send_message(config.ADMIN_ID, text, parse_mode=ParseMode.HTML)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Не удалось уведомить админа: %s", exc)


def send_invoice_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[])


async def send_payment(bot: Bot, chat_id: int) -> None:
    """Отправка настоящего счёта (send_invoice) на 270 ₽."""
    await bot.send_invoice(
        chat_id=chat_id,
        title="Полный гайд «Система из 3 шагов»",
        description=(
            "Диагностика волос, формула красителя и окислителя, "
            "пошаговое окрашивание и уход. Доступ к Mini App навсегда."
        ),
        payload="color_gaid_pro",
        provider_token=config.PAYMENT_PROVIDER_TOKEN,
        currency=config.CURRENCY,
        prices=[LabeledPrice(label="Полный гайд Color Gaid", amount=config.PRICE_RUB * 100)],
    )


# --- /start -------------------------------------------------------------------

@router.message(CommandStart(deep_link="buy"))
async def cmd_start_buy(message: Message) -> None:
    """Диплинк /start buy — человек пришёл с сайта: сразу счёт на оплату."""
    if config.PAYMENT_PROVIDER_TOKEN:
        await send_payment(message.bot, message.chat.id)
    else:
        await message.answer(TEXT_BUY_INTRO + "\n\n" + TEXT_DEMO_NOTE,
                             reply_markup=buy_kb())


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """Обычный /start — приветствие, фото и два пути."""
    hero = config.HERO_IMAGE_PATH
    if hero.exists():
        try:
            await message.answer_photo(
                photo=FSInputFile(str(hero)),
                caption=TEXT_WELCOME,
                reply_markup=welcome_kb(),
            )
            return
        except Exception as exc:  # noqa: BLE001
            logger.warning("Не удалось отправить фото приветствия: %s", exc)

    await message.answer(TEXT_WELCOME, reply_markup=welcome_kb())


# --- Кнопки покупки ------------------------------------------------------------

@router.callback_query(F.data == "buy")
async def cb_buy(callback: CallbackQuery) -> None:
    await callback.answer()
    if config.PAYMENT_PROVIDER_TOKEN:
        await send_payment(callback.bot, callback.message.chat.id)
    else:
        await callback.message.edit_text(
            TEXT_BUY_INTRO + "\n\n" + TEXT_DEMO_NOTE,
            reply_markup=buy_kb(),
        )


@router.callback_query(F.data == "pay_invoice")
async def cb_pay_invoice(callback: CallbackQuery) -> None:
    await callback.answer()
    await send_payment(callback.bot, callback.message.chat.id)


@router.callback_query(F.data == "pay_demo")
async def cb_pay_demo(callback: CallbackQuery) -> None:
    """Демо-оплата: имитируем успешную покупку и выдаём доступ."""
    await callback.answer("Демо-оплата засчитана!")
    await grant_access(callback.bot, callback.from_user, demo=True)
    try:
        await callback.message.edit_text(TEXT_PAID, reply_markup=paid_kb())
    except Exception:  # noqa: BLE001
        await callback.message.answer(TEXT_PAID, reply_markup=paid_kb())


@router.callback_query(F.data == "back_menu")
async def cb_back_menu(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.edit_text(TEXT_WELCOME, reply_markup=welcome_kb())


# --- Оплата ---------------------------------------------------------------------

async def grant_access(bot: Bot, user, demo: bool = False) -> None:
    """Уведомление админа об успешной покупке."""
    status = "демо-оплата (тест)" if demo else "оплата 270 ₽ получена"
    await notify_admin(bot, TEXT_ORDER_ADMIN.format(
        user_line=user_line(user),
        status=status,
    ))


@router.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery) -> None:
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def on_successful_payment(message: Message) -> None:
    """Успешная оплата: доступ покупателю + уведомление админу."""
    await message.answer(TEXT_PAID, reply_markup=paid_kb())
    await notify_admin(message.bot, TEXT_ORDER_ADMIN.format(
        user_line=user_line(message.from_user),
        status="оплата 270 ₽ получена ✅",
    ))


# --- Данные из Mini App ---------------------------------------------------------

@router.message(F.web_app_data)
async def on_web_app_data(message: Message) -> None:
    """Заявки из Mini App: лист ожидания и покупка из браузера."""
    import json

    raw = (message.web_app_data.data or "").strip()
    action = raw
    try:
        data = json.loads(raw)
        action = data.get("action", raw)
    except Exception:  # noqa: BLE001
        pass

    if action == "waitlist":
        await notify_admin(message.bot, TEXT_WAITLIST_ADMIN.format(
            user_line=user_line(message.from_user),
            action="лист ожидания курса 📝",
        ))
        await message.answer(
            "✅ Вы в листе ожидания! Мы напишем вам первыми, "
            "когда запустим полный курс."
        )
    elif action == "buy_guide":
        if config.PAYMENT_PROVIDER_TOKEN:
            await send_payment(message.bot, message.chat.id)
        else:
            await message.answer(
                TEXT_BUY_INTRO + "\n\n" + TEXT_DEMO_NOTE,
                reply_markup=buy_kb(),
            )
    else:
        await notify_admin(message.bot, TEXT_WAITLIST_ADMIN.format(
            user_line=user_line(message.from_user),
            action=f"данные из Mini App: <code>{raw[:200]}</code>",
        ))
        await message.answer(TEXT_MESSAGE_SENT)


# --- Свободный текст -> админу ---------------------------------------------------

@router.message(F.text)
async def forward_to_admin(message: Message) -> None:
    """Любое текстовое сообщение пересылаем админу, пользователю — спасибо."""
    await notify_admin(message.bot, TEXT_QUESTION_ADMIN.format(
        user_line=user_line(message.from_user),
        text=message.text or "",
    ))
    await message.answer(TEXT_MESSAGE_SENT)


# --- Запуск ----------------------------------------------------------------------

async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    me = await bot.get_me()
    logging.info("Бот @%s запущен (polling)", me.username)

    await bot.set_chat_menu_button(menu_button=MenuButtonDefault())
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Бот остановлен")
