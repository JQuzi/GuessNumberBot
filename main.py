import asyncio
import os
import random
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")


# Состояния
class Game(StatesGroup):
    playing = State()


bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)

from database import init_db, get_best_score, update_best_score, get_leaderboard


async def main():
    init_db()  # ← создаёт БД
    print("🚀 Угадай число! БД подключена.")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


@router.message(Command("start"))
async def start(message: Message, state: FSMContext):
    best = get_best_score(message.from_user.id, message.from_user.username or "Аноним")
    await message.answer(
        f"🎮 **Угадай число от 1 до 100**\n\n"
        f"Твой лучший счёт: **{best}** попыток\n\n"
        f"/new — новая игра\n/top — лидеры"
    )


@router.message(Command("new"))
async def new_game(message: Message, state: FSMContext):
    number = random.randint(1, 100)
    await state.update_data(number=number, attempts=0)
    await state.set_state(Game.playing)
    await message.answer("🔢 Загадай число от **1 до 100**")


@router.message(Game.playing, F.text.regexp(r'^\d+$'))
async def guess(message: Message, state: FSMContext):
    data = await state.get_data()
    secret = data["number"]
    attempts = data["attempts"] + 1

    guess_num = int(message.text)

    if guess_num == secret:
        best = get_best_score(message.from_user.id, message.from_user.username or "Аноним")
        if attempts < best:
            update_best_score(message.from_user.id, message.from_user.username or "Аноним", attempts)
            await message.answer(f"🎉 Угадал за **{attempts}** попыток!\n🆕 Новый рекорд!")
        else:
            await message.answer(f"✅ Угадал за **{attempts}** попыток!")
        await state.clear()
    elif guess_num < secret:
        await message.answer("📈 Больше!")
        await state.update_data(attempts=attempts)
    else:
        await message.answer("📉 Меньше!")
        await state.update_data(attempts=attempts)


@router.message(Command("top"))
async def top(message: Message):
    leaders = get_leaderboard()
    text = "🏆 **Лидерборд**:\n\n"
    for i, (name, score) in enumerate(leaders, 1):
        text += f"{i}. {name}: **{score}** попыток\n"
    await message.answer(text)


if __name__ == "__main__":
    if not BOT_TOKEN:
        print("❌ BOT_TOKEN!")
    else:
        asyncio.run(main())
