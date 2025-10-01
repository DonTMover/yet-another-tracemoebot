from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from os import getenv
import httpx
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file
BOT_TOKEN = getenv("BOT_TOKEN") # Bot token from environment variable


if not BOT_TOKEN:
    raise ValueError("No BOT_TOKEN provided. Please set the BOT_TOKEN environment variable.")


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Hello! Send me an image, and I'll try to identify the anime it is from using the trace.moe API.")

@dp.message(types.ContentType.PHOTO)
async def handle_photo(message: types.Message):
    pass


if __name__ == "__main__":
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.start_polling(bot)