import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from config import TOKEN, ADMIN_ID
import database as db
from datetime import datetime, timedelta
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

bot = Bot(token=TOKEN)
dp = Dispatcher()

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🧾 My Services")],
        [KeyboardButton(text="🛒 Buy Hosting")],
        [KeyboardButton(text="💳 Balance")],
        [KeyboardButton(text="🎟 Support")]
    ],
    resize_keyboard=True
)

plans = {
    "starter": 2,
    "pro": 5,
    "ultra": 10
}

@dp.message(Command("start"))
async def start(message: types.Message):
    await db.add_user(message.from_user.id)
    text = """
━━━━━━━━━━━━━━
🚀 Python Hosting Bot
━━━━━━━━━━━━━━

Welcome to mobile hosting panel
"""
    await message.answer(text, reply_markup=menu)

@dp.message(F.text == "💳 Balance")
async def balance(message: types.Message):
    bal = await db.get_balance(message.from_user.id)
    await message.answer(f"💰 Balance: ${bal}")

@dp.message(F.text == "🛒 Buy Hosting")
async def buy(message: types.Message):
    text = """
🛒 Plans:

starter - $2
pro - $5
ultra - $10

Type plan name to buy
"""
    await message.answer(text)

@dp.message(F.text.in_(["starter", "pro", "ultra"]))
async def process_buy(message: types.Message):
    price = plans[message.text]
    bal = await db.get_balance(message.from_user.id)

    if bal < price:
        await message.answer("❌ Not enough balance")
        return

    expiry = (datetime.utcnow() + timedelta(days=30)).strftime("%Y-%m-%d")

    await db.add_service(message.from_user.id, message.text, expiry)
    await db.add_balance(message.from_user.id, -price)

    await message.answer("✅ Hosting activated!")

@dp.message(F.text == "🧾 My Services")
async def services(message: types.Message):
    rows = await db.get_services(message.from_user.id)

    if not rows:
        await message.answer("No services found")
        return

    text = "🖥 Your services:\n\n"
    for plan, expiry in rows:
        text += f"{plan} → expires {expiry}\n"

    await message.answer(text)

@dp.message(Command("add"))
async def add_test(message: types.Message):
    await db.add_balance(message.from_user.id, 10)
    await message.answer("💰 $10 added (test)")

@dp.message(Command("admin"))
async def admin(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer("👑 Admin online")

@dp.message(F.text == "🎟 Support")
async def support(message: types.Message):
    await message.answer("Contact admin directly.")

async def main():
    await db.init_db()
    await dp.start_polling(bot)

asyncio.run(main())