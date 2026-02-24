import json

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import Message, BufferedInputFile
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    bot_token: str

    class Config:
        env_file = ".env"


settings = Settings()
bot = Bot(token=settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

seen_media_groups: set[str] = set()


def format_raw_data(message: Message) -> str:
    """Format message data as pretty JSON."""
    data = message.model_dump(exclude_none=True)
    return json.dumps(data, ensure_ascii=False, indent=2, default=str)


async def send_raw_data(message: Message) -> None:
    """Send raw data, as text or file if too large."""
    raw = format_raw_data(message)

    if len(raw) <= 4000:
        await message.answer(f"<pre>{raw}</pre>")
    else:
        await message.answer_document(
            BufferedInputFile(raw.encode(), filename="raw_data.json"),
            caption="Сообщение слишком большое, отправляю файлом"
        )


@dp.message(F.text == "/start")
async def start_handler(message: Message) -> None:
    await message.answer(
        "Привет! Отправь мне любое сообщение, и я покажу его raw data.\n\n"
        "Можно пересылать сообщения, отправлять медиа, стикеры и т.д."
    )


@dp.message(F.media_group_id)
async def media_group_handler(message: Message) -> None:
    if message.media_group_id in seen_media_groups:
        return
    seen_media_groups.add(message.media_group_id)
    await send_raw_data(message)


@dp.message()
async def raw_data_handler(message: Message) -> None:
    await send_raw_data(message)


async def main() -> None:
    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
