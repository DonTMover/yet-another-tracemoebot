import asyncio
import logging
import sys
from os import getenv
from urllib.parse import quote

from aiogram import Bot, Dispatcher, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message


from dotenv import load_dotenv
import httpx

load_dotenv()  # take environment variables from .env.
TOKEN = getenv("BOT_TOKEN")


dp = Dispatcher()


@dp.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    """
    This handler receives messages with `/start` command.
    :param message: Message object from Telegram
    """
    await message.answer(f"Hello, {html.bold(message.from_user.full_name)}!")


@dp.message()
async def handler(message: Message) -> None:
    if message.text:
        await message.answer(f"You said: {message.text}")
    elif message.photo:
        # get highest-resolution photo
        file_id = message.photo[-1].file_id
        file = await message.bot.get_file(file_id)
        file_url = f"https://api.telegram.org/file/bot{TOKEN}/{file.file_path}"

        # send preliminary status message that will be edited with the final result
        status_msg = await message.answer("Отправлено на проверку — анализ изображения...")

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                encoded_url = quote(file_url, safe=':/?#[]@!$&\'()*+,;=')
                resp = await client.get(f"https://api.trace.moe/search?anilistInfo=1&url={encoded_url}")
                resp.raise_for_status()
                data = resp.json()
        except httpx.HTTPStatusError as e:
            logging.error(f"API request failed with status {e.response.status_code}: {e.response.text}")
            await status_msg.edit_text("Извините, не удалось проанализировать изображение. Сервис распознавания временно недоступен.")
            return
        except httpx.RequestError as e:
            logging.error(f"Request error: {e}")
            await status_msg.edit_text("Извините, не удалось проанализировать изображение из-за сетевой ошибки.")
            return
        except Exception as e:
            logging.error(f"Unexpected error: {e}")
            await status_msg.edit_text("Извините, произошла ошибка при анализе изображения.")
            return

        results = data.get("result") or []
        if not results:
            await status_msg.edit_text("Совпадений не найдено.")
            return

        best = results[0]
        anilist = best.get("anilist", {})
        title_info = anilist.get("title", {}) if anilist else {}
        title = title_info.get("english") or title_info.get("romaji") or title_info.get("native") or "Unknown"
        episode = best.get("episode") or "?"
        similarity = best.get("similarity", 0.0)

        def fmt_time(t):
            if t is None:
                return "?"
            secs = int(t)
            m, s = divmod(secs, 60)
            return f"{m}:{s:02d}"

        timestamp = fmt_time(best.get("from"))
        preview = best.get("video") or best.get("image") or "No preview available"

        await message.answer(
            f"Title: {title}\nEpisode: {episode}\nSimilarity: {similarity:.2%}\nTimestamp: {timestamp}\nPreview: {preview}"
        )


async def main() -> None:
    # Initialize Bot instance with default bot properties which will be passed to all API calls
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    # And the run events dispatching
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())