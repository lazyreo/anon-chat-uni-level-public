from pyrogram import ContinuePropagation, StopPropagation, filters
from pyrogram.client import Client
from pyrogram.types import Message


@Client.on_message(filters.incoming, group=-2)
async def fulfill_pending_ask(client: Client, message: Message):
    waiters = getattr(client, "_ask_waiters", None)
    if not waiters:
        raise ContinuePropagation

    entry = waiters.get(message.chat.id)
    if entry is None:
        raise ContinuePropagation

    future, reply_filter = entry
    if future.done():
        raise ContinuePropagation

    if reply_filter is not None and not await reply_filter(client, message):
        raise ContinuePropagation

    future.set_result(message)
    raise StopPropagation