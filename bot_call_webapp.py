import os
import re
import requests
import asyncio
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, types
from aiogram.types import Message
from aiogram.filters import Command

load_dotenv()

TG_TOKEN = os.getenv("TG_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL")
WEBAPP_TOKEN = os.getenv("WEBAPP_TOKEN")

if not (TG_TOKEN and WEBAPP_URL and WEBAPP_TOKEN):
    raise SystemExit("Ошибка: в .env не заданы все переменные (TG_TOKEN, WEBAPP_URL, WEBAPP_TOKEN)")

bot = Bot(token=TG_TOKEN)
dp = Dispatcher()

EMAIL_RE = re.compile(r"[^@]+@[^@]+\.[^@]+")

@dp.message(Command("start"))
@dp.message(Command("help"))
async def start(message: Message):
    await message.answer("Привет! Отправь мне свой Google e-mail, и я создам персональную копию трекера.")

@dp.message(Command("buy"))
async def buy(message: Message):
    await message.answer("Пришли, пожалуйста, свой Google e-mail (например: example@gmail.com).")

@dp.message()
async def handle_email(message: Message):
    email = message.text.strip()

    if not EMAIL_RE.match(email):
        await message.answer("Это не похоже на корректный e-mail. Попробуй ещё раз.")
        return

    name = message.from_user.full_name or message.from_user.username or "User"

    params = {
        "token": WEBAPP_TOKEN,
        "email": email,
        "name": name
    }

    await message.answer("Создаю копию... Подожди 2–3 секунды ⏳")

    try:
        resp = requests.get(WEBAPP_URL, params=params, timeout=30)
        data = resp.json()
    except Exception as e:
        await message.answer(f"Ошибка при подключении к WebApp: {e}")
        return

    if data.get("success"):
        link = data["link"]
        await message.answer(f"Готово! 🎉\nТвоя персональная копия:\n{link}")
    else:
        await message.answer(f"Ошибка со стороны WebApp:\n{data.get('error')}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
