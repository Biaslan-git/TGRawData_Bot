import asyncio
import json

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import Message
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    bot_token: str

    class Config:
        env_file = ".env"


settings = Settings()
bot = Bot(token=settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


def format_raw_data(message: Message) -> str:
    """Format message data as pretty JSON, excluding None values."""
    data = message.model_dump(exclude_none=True)
    return json.dumps(data, ensure_ascii=False, indent=2, default=str)


@dp.message(F.text == "/start")
async def start_handler(message: Message) -> None:
    await message.answer(
        "Привет! Отправь мне любое сообщение, и я покажу его raw data.\n\n"
        "Можно пересылать сообщения, отправлять медиа, стикеры и т.д."
    )


@dp.message()
async def raw_data_handler(message: Message) -> None:
    raw = format_raw_data(message)

    # Telegram limit is 4096 chars, split if needed
    if len(raw) <= 4000:
        await message.answer(f"<pre>{raw}</pre>")
    else:
        # Send as document if too long
        from io import BytesIO
        file = BytesIO(raw.encode())
        file.name = "raw_data.json"
        from aiogram.types import BufferedInputFile
        await message.answer_document(
            BufferedInputFile(file.getvalue(), filename="raw_data.json"),
            caption="Сообщение слишком большое, отправляю файлом"
        )


async def main() -> None:
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
