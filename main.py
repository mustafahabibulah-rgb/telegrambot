import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import ChatMemberUpdatedFilter, IS_MEMBER, IS_NOT_MEMBER
from dotenv import load_dotenv
from sqlalchemy import BigInteger, Column, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

logging.basicConfig(level=logging.INFO)
load_dotenv()

TOKEN = os.getenv("TOKEN")

GROUP_1_ID = -5242993488
GROUP_2_ID = -5146230560

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "bot_v2.db")

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
Session = sessionmaker(bind=engine)
Base = declarative_base()


class UserBase(Base):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True)
    name = Column(String, nullable=False)
    language = Column(String, default="ru")
    phone = Column(String, nullable=True)
    group_id = Column(BigInteger, nullable=True)


def init_database():
    Base.metadata.create_all(bind=engine)



LANGUAGES = {
    "🇷🇺 Русский": "ru",
    "🇸🇦 Арабский": "ar",
    "🇬🇧 Английский": "en",
    "🇹🇷 Турецкий": "tr",
    "🇪🇸 Испанский": "es",
    "🇨🇳 Китайский": "zh",
    "🇫🇷 Французский": "fr",
    "🇩🇪 Немецкий": "de",
    "🇮🇳 Хинди": "hi",
    "🇧🇷 Португальский": "pt",
}
SUPPORTED_LANG_CODES = set(LANGUAGES.values())

bot = Bot(token=TOKEN)
dp = Dispatcher()











def db_get_user(telegram_id: int):
    with Session() as session:
        return session.query(UserBase).filter_by(id=telegram_id).first()


def db_get_all_users():
    with Session() as session:
        return session.query(UserBase).all()


def db_save_user(telegram_id: int, name: str, language: str = "ru"):
    with Session() as session:
        user = session.query(UserBase).filter_by(id=telegram_id).first()
        if not user:
            user = UserBase(id=telegram_id, name=name, language=language)
            session.add(user)
        else:
            user.name = name
            if not user.language:
                user.language = language
        session.commit()


def db_update_language(telegram_id: int, language_code: str):
    with Session() as session:
        user = session.query(UserBase).filter_by(id=telegram_id).first()
        if user:
            user.language = language_code
            session.commit()


def db_set_group(telegram_id: int, group_id: int):
    with Session() as session:
        user = session.query(UserBase).filter_by(id=telegram_id).first()
        if user:
            user.group_id = group_id
            session.commit()


def db_save_contact(contact_id: int, contact_name: str, contact_phone: str):
    with Session() as session:
        contact_user = session.query(UserBase).filter_by(id=contact_id).first()
        if not contact_user:
            contact_user = UserBase(
                id=contact_id,
                name=contact_name,
                phone=contact_phone,
            )
            session.add(contact_user)
        else:
            contact_user.name = contact_name
            contact_user.phone = contact_phone
        session.commit()


def detect_user_language(telegram_lang_code: str | None) -> str:
    if not telegram_lang_code:
        return "ru"
    short_code = telegram_lang_code.lower().split("-")[0]
    return short_code if short_code in SUPPORTED_LANG_CODES else "ru"


def get_language_keyboard() -> types.ReplyKeyboardMarkup:
    buttons = [types.KeyboardButton(text=lang_name) for lang_name in LANGUAGES.keys()]
    keyboard_rows = [buttons[i : i + 2] for i in range(0, len(buttons), 2)]
    return types.ReplyKeyboardMarkup(keyboard=keyboard_rows, resize_keyboard=True)


@dp.my_chat_member(
    ChatMemberUpdatedFilter(member_status_changed=IS_NOT_MEMBER >> IS_MEMBER)
)
async def bot_added_to_group(event: types.ChatMemberUpdated):
    if event.chat.type in ["group", "supergroup"]:
        user_id = event.from_user.id
        group_id = event.chat.id
        user_name = event.from_user.first_name or event.from_user.username or "Unknown"
        default_lang = detect_user_language(event.from_user.language_code)

        db_save_user(user_id, user_name, default_lang)
        db_set_group(user_id, group_id)

        await event.answer(
            "✅ Группа успешно привязана к вашему аккаунту!\n"
            "Теперь вернитесь в личные сообщения с ботом и снова нажмите /start."
        )


@dp.message(F.text == "/start")
async def start_handler(message: types.Message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name or message.from_user.username or "Unknown"
    default_lang = detect_user_language(message.from_user.language_code)

    db_save_user(user_id, user_name, default_lang)

    if message.chat.type == "private":
        user = db_get_user(user_id)

        if not user or not user.group_id:
            await message.answer(
                "⚠️ У вас ещё не привязана группа!\n\n"
                "1. Создайте новую группу в Telegram.\n"
                "2. Добавьте туда этого бота.\n"
                "3. После этого снова нажмите /start здесь."
            )
            return

        await message.answer("📋 Выберите язык", reply_markup=get_language_keyboard())
    else:
        await message.answer("бот переводчик")


@dp.message(F.text.in_(LANGUAGES.keys()))
async def language_handler(message: types.Message):
    lang_code = LANGUAGES[message.text]
    db_update_language(message.from_user.id, lang_code)

    await message.answer(
        f"✅ Выбран язык: {message.text}\n\n"
        "Отправь контакт собеседника через меню Telegram:\n📎 → Контакт"
    )


@dp.message(F.contact)
async def contact_handler(message: types.Message):
    contact = message.contact

    sender_id = message.from_user.id
    sender_name = message.from_user.first_name or message.from_user.username or "Unknown"
    default_lang = detect_user_language(message.from_user.language_code)

    contact_id = contact.user_id
    contact_phone = contact.phone_number
    contact_first_name = contact.first_name
    contact_last_name = contact.last_name or ""
    contact_full_name = f"{contact_first_name} {contact_last_name}".strip()

    db_save_user(sender_id, sender_name, default_lang)

    if contact_id:
        db_save_contact(contact_id, contact_full_name, contact_phone)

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


@dp.message(F.text == "/db")
async def show_db_handler(message: types.Message):
    users = db_get_all_users()

    if not users:
        await message.answer("📭 База данных пуста")
        return

    text = "📊 Пользователи в БД:\n\n"
    for user in users:
        text += (
            f"🆔 ID: {user.id} | "
            f"👤 Имя: {user.name} | "
            f"🌐 Язык: {user.language} | "
            f"👥 Группа: {user.group_id or 'нет'}"
        )
        if user.phone:
            text += f" | 📞 {user.phone}"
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































