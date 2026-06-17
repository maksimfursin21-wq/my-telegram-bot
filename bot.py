import asyncio
import time
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
)

# ---------------- CONFIG ----------------
TOKEN = "8759320096:AAFlxEd4sfEtOnsG1NR4eV8ALjnZ3pVvsJI"
TEACHER_ID = 1651630876
ADMIN_ID = 1651630876

active_users = {}

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())


# ---------------- STATES ----------------
class Registration(StatesGroup):
    level = State()
    name = State()
    phone = State()
    age = State()
    goal = State()
    time = State()
    confirm = State()


# ---------------- START ----------------
@dp.message(CommandStart())
async def start(message: Message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📚 Записаться", callback_data="start_signup")]
        ]
    )

    await message.answer(
        "🇫🇷 Добро пожаловать в школу французского!",
        reply_markup=keyboard
    )


# ---------------- START SIGNUP ----------------
@dp.callback_query(F.data == "start_signup")
async def choose_level(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    active_users[callback.from_user.id] = time.time()

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="A1", callback_data="lvl_A1"),
                InlineKeyboardButton(text="A2", callback_data="lvl_A2"),
            ],
            [
                InlineKeyboardButton(text="B1", callback_data="lvl_B1"),
                InlineKeyboardButton(text="B2", callback_data="lvl_B2"),
            ],
            [InlineKeyboardButton(text="C1", callback_data="lvl_C1")],
        ]
    )

    await callback.message.edit_text(
        "Выберите уровень:",
        reply_markup=keyboard
    )
    await state.set_state(Registration.level)


# ---------------- LEVEL ----------------
@dp.callback_query(F.data.startswith("lvl_"))
async def get_level(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    level = callback.data.replace("lvl_", "")
    await state.update_data(level=level)

    await callback.message.answer("Введите ваше имя:")
    await state.set_state(Registration.name)


# ---------------- NAME ----------------
@dp.message(Registration.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📞 Отправить номер", request_contact=True)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )

    await message.answer(
        "Отправьте номер телефона кнопкой:",
        reply_markup=keyboard
    )
    await state.set_state(Registration.phone)


# ---------------- PHONE ----------------
@dp.message(Registration.phone)
async def get_phone(message: Message, state: FSMContext):
    if not message.contact:
        await message.answer("Пожалуйста, отправьте номер через кнопку 📞")
        return

    phone = message.contact.phone_number
    await state.update_data(phone=phone)

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="👶 До 18", callback_data="age_u18"),
                InlineKeyboardButton(text="🧑 18–30", callback_data="age_18_30"),
            ],
            [
                InlineKeyboardButton(text="👨 30–50", callback_data="age_30_50"),
                InlineKeyboardButton(text="👴 50+", callback_data="age_50"),
            ],
        ]
    )

    await message.answer("Выберите возраст:", reply_markup=keyboard)
    await state.set_state(Registration.age)


# ---------------- AGE ----------------
@dp.callback_query(F.data.startswith("age_"))
async def get_age(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    age = callback.data.replace("age_", "")
    await state.update_data(age=age)

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✈️ Переезд", callback_data="goal_move")],
            [InlineKeyboardButton(text="🎓 Учёба", callback_data="goal_study")],
            [InlineKeyboardButton(text="💼 Работа", callback_data="goal_work")],
            [InlineKeyboardButton(text="❤️ Для себя", callback_data="goal_fun")],
        ]
    )

    await callback.message.edit_text(
        "Цель изучения:",
        reply_markup=keyboard
    )
    await state.set_state(Registration.goal)


# ---------------- GOAL ----------------
@dp.callback_query(F.data.startswith("goal_"))
async def get_goal(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    goal = callback.data.replace("goal_", "")
    await state.update_data(goal=goal)

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🌅 Утро", callback_data="time_morning")],
            [InlineKeyboardButton(text="☀️ День", callback_data="time_day")],
            [InlineKeyboardButton(text="🌙 Вечер", callback_data="time_evening")],
            [InlineKeyboardButton(text="🕒 Гибкий", callback_data="time_any")],
        ]
    )

    await callback.message.edit_text(
        "Удобное время занятий:",
        reply_markup=keyboard
    )
    await state.set_state(Registration.time)


# ---------------- TIME ----------------
@dp.callback_query(F.data.startswith("time_"))
async def get_time(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    lesson_time = callback.data.replace("time_", "")
    await state.update_data(time=lesson_time)

    data = await state.get_data()

    text = f"""
📋 Проверьте данные:

📚 Уровень: {data.get('level', '-')}
👤 Имя: {data.get('name', '-')}
📞 Телефон: {data.get('phone', '-')}
🎂 Возраст: {data.get('age', '-')}
🎯 Цель: {data.get('goal', '-')}
🕒 Время: {data.get('time', '-')}
"""

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Отправить", callback_data="send")],
            [InlineKeyboardButton(text="🔄 Заполнить заново", callback_data="restart")],
        ]
    )

    await callback.message.edit_text(text, reply_markup=keyboard)
    await state.set_state(Registration.confirm)


# ---------------- RESTART ----------------
@dp.callback_query(F.data == "restart")
async def restart(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    active_users.pop(callback.from_user.id, None)
    await state.clear()
    await callback.message.edit_text("Начнём заново. Нажмите /start")


# ---------------- SEND ----------------
@dp.callback_query(F.data == "send")
async def send(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    data = await state.get_data()

    text = f"""
🔥 НОВАЯ ЗАЯВКА

📚 Уровень: {data.get('level', '-')}
👤 Имя: {data.get('name', '-')}
📞 Телефон: {data.get('phone', '-')}
🎂 Возраст: {data.get('age', '-')}
🎯 Цель: {data.get('goal', '-')}
🕒 Время: {data.get('time', '-')}

Telegram: @{callback.from_user.username or 'нет username'}
ID: {callback.from_user.id}
"""

    try:
        await bot.send_message(TEACHER_ID, text)
        active_users.pop(callback.from_user.id, None)

        await callback.message.edit_text(
            "✅ Заявка отправлена! Преподаватель скоро свяжется с вами."
        )

    except Exception as e:
        await callback.message.answer(f"Ошибка отправки:\n{e}")

    await state.clear()


# ---------------- ADMIN ----------------
@dp.message(F.text == "/admin")
async def admin_panel(message: Message):
    if message.from_user.id != ADMIN_ID:
        return

    await message.answer(
        "📊 АДМИН-ПАНЕЛЬ\n\n"
        "/stats — статистика"
    )


@dp.message(F.text == "/stats")
async def stats(message: Message):
    if message.from_user.id != ADMIN_ID:
        return

    await message.answer(
        f"⏳ Незавершённых заявок: {len(active_users)}"
    )


# ---------------- REMINDER ----------------
async def reminder_loop(bot: Bot):
    while True:
        now = time.time()

        for user_id, start_time in list(active_users.items()):
            if now - start_time > 60:
                try:
                    await bot.send_message(
                        user_id,
                        "⏰ Вы не завершили заявку.\nНажмите /start чтобы продолжить."
                    )
                    del active_users[user_id]
                except Exception:
                    pass

        await asyncio.sleep(60)


# ---------------- RUN ----------------
async def main():
    asyncio.create_task(reminder_loop(bot))
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())