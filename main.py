import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F, types
from dotenv import load_dotenv

from database.connection import Session, init_database
from database.models import UserBase
from services.user_service import get_all_users, save_contact_to_db, save_user_to_db
from database.connection import Session



logging.basicConfig(level=logging.INFO)

load_dotenv()

TOKEN = os.getenv("TOKEN")

GROUP_1_ID = -5242993488
GROUP_2_ID = -5146230560

bot = Bot(token=TOKEN)
dp = Dispatcher()




@dp.message(F.text == "/start")
async def start_handler(message: types.Message):
    user_name = (
        message.from_user.first_name or message.from_user.username or "Unknown"
    )
    save_user_to_db(message.from_user.id, user_name)

    if message.chat.type == "private":
        keyboard = types.ReplyKeyboardMarkup(
            keyboard=[
                [
                    types.KeyboardButton(text="руски"),
                    types.KeyboardButton(text="арабски"),
                ]
            ],
            resize_keyboard=True,
        )
        await message.answer("📋 Выберите язык", reply_markup=keyboard)
    else:
        await message.answer("бот переводчик")


@dp.message(F.text.in_(["руски", "арабски"]))
async def language_handler(message: types.Message):
    with Session() as session:
        user = (
            session.query(UserBase).filter_by(id=message.from_user.id).first()
        )
        if user:
            user.name = f"{message.text}\n{user.name}"
            session.commit()
            print(
                f"🌐 Язык {message.text} сохранён для пользователя {message.from_user.id}"
            )

    await message.answer(
        "Отправь контакт собеседника через меню Telegram:\n📎 → Контакт"
    )


@dp.message(F.contact)
async def contact_handler(message: types.Message):
    contact = message.contact

    sender_id = message.from_user.id
    sender_name = (
        message.from_user.first_name or message.from_user.username or "Unknown"
    )

    contact_id = contact.user_id
    contact_phone = contact.phone_number
    contact_first_name = contact.first_name
    contact_last_name = contact.last_name or ""
    contact_full_name = f"{contact_first_name} {contact_last_name}".strip()

    save_user_to_db(sender_id, sender_name)

    if contact_id:
        save_contact_to_db(
            sender_id, contact_id, contact_full_name, contact_phone
        )

    text = (
        "✅ Контакт получен и сохранён в базу данных!\n\n"
        f"👤 Отправитель: {sender_name}\n"
        f"📱 Контакт: {contact_full_name}\n"
        f"📞 Телефон: {contact_phone}\n"
        f"🆔 ID контакта: {contact_id or 'Не указан'}"
    )

    await message.reply(text)


@dp.message(F.text == "/id")
async def get_chat_id(message: types.Message):
    await message.answer(f"Ваш ID: {message.chat.id}")















def save_user_to_db(telegram_id: int, user_name: str, language: str = "ru"):
    """
    Создаёт пользователя с языком, если его нет в базе.
    Если уже существует — обновляет имя (и язык, если он был не установлен).
    """
    with Session() as session:
        user = session.query(UserBase).filter_by(id=telegram_id).first()
        if not user:
            user = UserBase(
                id=telegram_id,
                name=user_name,
                language=language
            )
            session.add(user)
            print(f"👤 Создан новый пользователь {telegram_id} с языком {language}")
        else:
            user.name = user_name
            if not user.language:
                user.language = language
        session.commit()


def update_user_language(telegram_id: int, language_code: str):
    """Обновляет выбранный язык пользователя."""
    with Session() as session:
        user = session.query(UserBase).filter_by(id=telegram_id).first()
        if user:
            user.language = language_code
            session.commit()
            print(f"🌐 Язык пользователя {telegram_id} изменен на {language_code}")










from services.user_service import save_user_to_db, update_user_language


@dp.message(F.text == "/start")
async def start_handler(message: types.Message):
    user_name = (
        message.from_user.first_name or message.from_user.username or "Unknown"
    )

    user_tg_lang = message.from_user.language_code or "ru"
    default_lang = "ar" if "ar" in user_tg_lang else "ru"

    save_user_to_db(
        telegram_id=message.from_user.id,
        user_name=user_name,
        language=default_lang
    )

    if message.chat.type == "private":
        keyboard = types.ReplyKeyboardMarkup(
            keyboard=[
                [
                    types.KeyboardButton(text="руски"),
                    types.KeyboardButton(text="арабски"),
                ]
            ],
            resize_keyboard=True,
        )
        await message.answer("📋 Выберите язык", reply_markup=keyboard)
    else:
        await message.answer("бот переводчик")


@dp.message(F.text.in_(["руски", "арабски"]))
async def language_handler(message: types.Message):
    selected_lang = "ru" if message.text == "руски" else "ar"

    update_user_language(message.from_user.id, selected_lang)

    await message.answer(
        "Отправь контакт собеседника через меню Telegram:\n📎 → Контакт"
    )








@dp.message(F.text == "/db")
async def show_db_handler(message: types.Message):
    """Показывает содержимое базы данных"""
    users = get_all_users()

    if not users:
        await message.answer("📭 База данных пуста")
        return

    text = "📊 Пользователи в БД:\n\n"
    for user in users:
        text += f"🆔 ID: {user.id}, 👤 Имя: {user.name}"
        if user.phone:
            text += f", 📞 {user.phone}"
        text += "\n"

    await message.answer(text)


@dp.message()
async def forward_messages(message: types.Message):
    if message.chat.id == GROUP_1_ID:
        await message.copy_to(GROUP_2_ID)
    elif message.chat.id == GROUP_2_ID:
        await message.copy_to(GROUP_1_ID)




async def main():
    init_database()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())


































