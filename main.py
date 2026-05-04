import asyncio
import random
import re
import time
import json
import os
import signal
from aiogram import Bot, Dispatcher, types, F
from aiogram.utils.markdown import hlink
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
from aiogram.exceptions import TelegramBadRequest, TelegramRetryAfter

# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---

def fmt_space(n):
    """Делает число красивым: 10000 -> 10 000"""
    return f"{n:,}".replace(",", " ")

def get_color_emoji(n):
    return "🟢" if n == 0 else ("🔴" if n in RED_NUMS else "⚫")

# --- НАСТРОЙКИ ---
API_TOKEN = '8733339328:AAFbPudOFbQcjkIniiWqnYYLrgK_op8rYcI' 
ADMIN_ID = 7737537535 

PROMOS_FILE = 'promos.json'

NUMBER_STICKERS = {
    0: "CAACAgIAAxkBAAIB7GnMEHTzScfNYA8vqnENzfNmsvJQAAIxcQACwY-oS-C0sJmfrQEJOgQ",
    1: "CAACAgIAAxkBAAICY2nMFuuYm1O6MeEOrE6kIUlxBrIgAAJibQACxX-pS_BXYj47_3YzOgQ",
    2: "CAACAgIAAxkBAAIBz2nMD54AARmXDI2UjH5XFIu2jRrVDQACu3AAAmt8qUuMHj22bDK7hDoE",
    3: "CAACAgIAAxkBAAICDGnMEwOpGvGuR45oYTpOvH7-NaSbAAJ_awAChs2pS_k2EHscsHMtOgQ",
    4: "CAACAgIAAxkBAAICLGnMFFUlvPKKyiL4BicYT8EXxERAAAIZbAACCZaoS8Npzo5cAAFidjoE",
    5: "CAACAgIAAxkBAAIBvWnMDv49fjLqhhYWFMV__io0dv7oAAJobwAC9nSpSzXRYISSrFfcOgQ",
    6: "CAACAgIAAxkBAAICVGnMFciuKDeNaQ0ylX4vlbjHyNYyAAIicAACSSCpS6betiFUYw5jOgQ",
    7: "CAACAgIAAxkBAAICYmnMFuoScYZZlrz_QdKVxzwJkWJIAAKmZQACDFCwS846uoxbMOz3OgQ",
    8: "CAACAgIAAxkBAAICL2nMFF2vx9Zzdi1v9YUs5pOOBt0oAAJpdwACrqOxSwZCP_cVJSUTOgQ",
    9: "CAACAgIAAxkBAAICM2nMFF-AEx5oI2LIUaB9EwAB_sL2bgACg2YAArU-qUvBsA5QppMYBDoE",
    10: "CAACAgIAAxkBAAIB62nMEFiAfghv7pI9EmQalxablPTLAAIIbAACf0qoS2X1__wZ-cAsOgQ",
    11: "CAACAgIAAxkBAAIB02nMD6C2X9zrv1nOED2yx0xl_lowAALeawACOX6pS2AJamyKKTikOgQ",
    12: "CAACAgIAAxkBAAICDWnMEwT3wjqorQHB-1OjdYJyPjG3AAJzdwACpmSoSxkFgdm1vgewOgQ",
    13: "CAACAgIAAxkBAAICemnMF87WNlS18VmBut47LDmEmi5OAAL1ZQACpS2wS7gD91hUGXcTOgQ",
    14: "CAACAgIAAxkBAAICXmnMFumQNuGhrTo3TCiFkofvAAG1PgACaHUAAm06qUubaUhHHkRQtDoE",
    15: "CAACAgIAAxkBAAICLWnMFFl4EaWuzN13AAE3ZNWiVVykHQACXnIAArg5qUueqto_IaZInToE",
    16: "CAACAgIAAxkBAAIB6WnMEFZe_FmMQjYFGg88PQ_rh-C-AALedAACXYuoS2LbTcv4YdnxOgQ",
    17: "CAACAgIAAxkBAAICDmnMEwS_EwXN4PiAvTM5LKmC5sk5AAL5cQADyqhLPL6kTTa3_sM6BA",
    18: "CAACAgIAAxkBAAIB_2nMEdau9ZRx56WKd7gTb5DMeV2pAAK7cQAClqipS3j426tQd1ALOgQ",
    19: "CAACAgIAAxkBAAIB0GnMD5-iZLA-m94qCn29eJiLbI-CAALTbwACFG-oSziEB1gSrr6wOgQ",
    20: "CAACAgIAAxkBAAICKWnMFFNUXH5LlImI4GsU6A7Pe0agAAKaYwACf62pS4iiUDSFR0a7OgQ",
    21: "CAACAgIAAxkBAAICKmnMFFNLWYJtPpOiXcvUabB4gLcqAAIOeQACQmGoSyHZWALvvqtFOgQ",
    22: "CAACAgIAAxkBAAICXWnMFum6mUrZ9_iyJnlLSZrRkk7FAAKidQACW3ioS57bJaI8iXxFOgQ",
    23: "CAACAgIAAxkBAAIB6mnMEFa0lFb-nUJP52D9-61QE7czAALFcQACeY2oSxlUW8fv_LmXOgQ",
    24: "CAACAgIAAxkBAAIBjGnMCV0nG1fR1Kkn-RLsZVatiI5CAALieQACsXGwS7coCmwujqd8OgQ",
    25: "CAACAgIAAxkBAAICK2nMFFS0NkQdUETNYjIrxa5tacl4AAJ_cwACSKqpS3Z1Rtbz5CD0OgQ",
    26: "CAACAgIAAxkBAAICYGnMFur5BedT0PDEG4DiJdQZ4mhXAAI-awAC__mxS4aGkpB9THDAOgQ",
    27: "CAACAgIAAxkBAAIB0mnMD6AWwcydB2RH73ZWdm0r5qaGAAI9bQACmPWoS_AIYwu8GfFtOgQ",
    28: "CAACAgIAAxkBAAICX2nMFupvtlHpgK3oSMQRb80dARq4AAK7bAACJSSoSxMweWRCg47LOgQ",
    29: "CAACAgIAAxkBAAICEGnMEwXuK3T0hzKYApiND3La1uDzAALfbgACHtWpS17RRzdqh8rDOgQ",
    30: "CAACAgIAAxkBAAICJGnME_JgAasBgtIm0-Xx09apT_M_AALcbQACOgawS6a-krzx53S7OgQ",
    31: "CAACAgIAAxkBAAIB6GnMEFaSgyIv64NMMKa24NDbnv2yAAIWbwACZGapS8XIF1b-veMEOgQ",
    32: "CAACAgIAAxkBAAIBxWnMD0UmEE_XovGNPL75Zd7jvYOqAAJjcQACUEKxS6dWwVP1E7HPOgQ",
    33: "CAACAgIAAxkBAAIBymnMD3t9KeXmlRRuvD8IKkx8Kwh6AAJRcgACKJuxS7u3yZqd0ZC5OgQ",
    34: "CAACAgIAAxkBAAIB0WnMD5_hxZPnTTXCaAvVC0M5JaPcAAK9aAACzZeoSwtiUBA0gaUNOgQ",
    35: "CAACAgIAAxkBAAICMGnMFF2RBySHGKW68PfC90IlIQ5WAAJRbwACL0moS4HHKaEP45LdOgQ",
    36: "CAACAgIAAxkBAAICMGnMFF2RBySHGKW68PfC90IlIQ5WAAJRbwACL0moS4HHKaEP45LdOgQ",
}

def load_promos():
    if os.path.exists(PROMOS_FILE):
        with open(PROMOS_FILE, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except:
                return {}
    return {}

def save_promos(data):
    with open(PROMOS_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


# --- ПУТИ ДЛЯ BOTHOST ---
prefix = '' # Файлы будут сохраняться в корневой папке бота
DB_FILE = 'database.json'
BETS_FILE = 'bets_storage.json'
HISTORY_FILE = 'history.json'
ACTIVE_GAMES_FILE = 'active_games.json'
BANS_FILE = 'bans.json'
PROMOS_FILE = 'promos.json'


def load_bans():
    try:
        with open(BANS_FILE, "r") as f: # Правильно: используем переменную
            return set(json.load(f))
    except:
        return set()

def save_bans():
    with open("bans.json", "w") as f:
        json.dump(list(banned_users), f)

banned_users = load_bans() # Загружаем баны при запуске




PYRAMID_MULTIPLIERS = [1.1, 1.5, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 124.0, 248.0]
PYRAMID_ICONS = ["🏛", "🎪", "🕌", "🕍", "🕋", "🏰", "🗼", "🏘", "🏠", "👑"]

RED_NUMS = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]
BLACK_NUMS = [2, 4, 6, 8, 10, 11, 13, 15, 17, 20, 22, 24, 26, 28, 29, 31, 33, 35]

bot = Bot(token=API_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()

# Добавь darts_games в конец списка
users, current_bets, history, round_timers, user_games, game_locks, pyramid_games, cube_games, darts_games = {}, {}, {}, {}, {}, {}, {}, {}, {}

# --- ФУНКЦИИ СОХРАНЕНИЯ (ВСТАВИТЬ В НАЧАЛО) ---

def save_active_games():
    data = {
        "mines": user_games,
        "pyramid": pyramid_games,
        "cubes": cube_games,
        "darts": darts_games  # Добавили дартс
    }
    try:
        with open(ACTIVE_GAMES_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Ошибка сохранения активных игр: {e}")

def restore_bets_on_startup():
    if not os.path.exists(ACTIVE_GAMES_FILE):
        return
    try:
        with open(ACTIVE_GAMES_FILE, 'r', encoding='utf-8') as f:
            all_data = json.load(f)
        
        with open(ACTIVE_GAMES_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f)

        count = 0
        # Добавили 'darts' в список ключей для проверки
        for key in ['mines', 'pyramid', 'cubes', 'darts']:
            game_dict = all_data.get(key, {})
            for uid, g in game_dict.items():
                u_id = int(uid)
                if u_id in users:
                    users[u_id]['balance'] += g.get('bet', 0)
                    count += 1
        
        if count > 0:
            save_data()
            print(f"✅ Восстановлено активных ставок: {count}")
    except Exception as e:
        print(f"❌ Ошибка восстановления: {e}")

async def on_shutdown_mines(bot: Bot):
    print("⚠️ Бот выключается, возвращаю FLIR...")
    count = 0
    # Собираем все игры для возврата перед выключением
    lists_to_refund = [user_games, pyramid_games, cube_games, darts_games]
    for game_dict in lists_to_refund:
        for uid, g in game_dict.items():
            u_id = int(uid)
            if u_id in users:
                users[u_id]['balance'] += g.get('bet', 0)
                count += 1
    save_data()
    print(f"✅ Успешно вернули {count} ставок.")


def load_data():
    global users, current_bets, history
    # Загрузка основной базы пользователей
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                users = {int(k): v for k, v in data.items()}
        except: 
            users = {}
    
    # Загрузка ставок рулетки
    if os.path.exists(BETS_FILE):
        try:
            with open(BETS_FILE, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                current_bets = {int(k): v for k, v in loaded.items()} if isinstance(loaded, dict) else {}
            if current_bets: 
                refund_all() # Возврат за рулетку при краше
        except: 
            current_bets = {}

    # Загрузка истории рулетки
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                history = {int(k): v for k, v in loaded.items()} if isinstance(loaded, dict) else {}
        except: 
            history = {}

# Группируем все сохранения в одном месте
def save_data():
    with open(DB_FILE, 'w', encoding='utf-8') as f: 
        json.dump(users, f, ensure_ascii=False, indent=4)

def save_bets():
    with open(BETS_FILE, 'w', encoding='utf-8') as f: 
        json.dump(current_bets, f, ensure_ascii=False, indent=4)

def save_history():
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f: 
        json.dump(history, f, ensure_ascii=False, indent=4)

def refund_all():
    global current_bets
    for cid, bets in current_bets.items():
        for b in bets:
            uid = b['user_id']
            if uid in users: users[uid]['balance'] += b['amount']
    current_bets = {}; save_data(); save_bets()

def handle_signal(sig, frame): refund_all(); os._exit(0)
signal.signal(signal.SIGINT, handle_signal); signal.signal(signal.SIGTERM, handle_signal)

def get_color_emoji(n): return "🟢" if n == 0 else ("🔴" if n in RED_NUMS else "⚫")
def get_roulette_multiplier(count): return 36 if count == 1 else round((36 / count) * 0.972, 3)

def init_user(user_id, name, chat_id=None):
    if user_id not in users: 
        users[user_id] = {"balance": 5000, "name": name, "chats": []}
    if "chats" not in users[user_id]:
        users[user_id]["chats"] = []
    if chat_id and chat_id < 0 and chat_id not in users[user_id]["chats"]:
        users[user_id]["chats"].append(chat_id)
    save_data()

async def send_smart_msg(message: types.Message, lines: list):
    chunk = ""
    for line in lines:
        if len(chunk) + len(line) > 3900: await message.answer(chunk); chunk = ""
        chunk += line + "\n"
    if chunk: await message.answer(chunk)

# --- КЛАВИАТУРЫ ---
def get_pyramid_kb(level_index, user_id):
    builder = InlineKeyboardBuilder()
    current_icon = PYRAMID_ICONS[level_index] if level_index < len(PYRAMID_ICONS) else "🚪"
    for i in range(1, 5):
        builder.button(text=f"{current_icon} {i}", callback_data=f"pstep_{i}_{user_id}")
    builder.button(text="💰 Забрать выигрыш", callback_data=f"ptake_{user_id}")
    builder.adjust(2, 2, 1)
    return builder.as_markup()

def create_mines_keyboard(game, game_over=False):
    builder = InlineKeyboardBuilder()
    EMPTY_ICON = "⠀" 
    CLOSED_CELL = "❓" 
    for i in range(25):
        if i in game['opened']:
            text = "💣" if game['board'][i] == 1 else EMPTY_ICON
        else:
            if game_over:
                text = "💣" if game['board'][i] == 1 else EMPTY_ICON
            else:
                text = CLOSED_CELL
        builder.add(InlineKeyboardButton(text=text, callback_data=f"mstep_{i}"))
    builder.adjust(5) 
    if not game_over:
        if len(game['opened']) > 0: builder.row(InlineKeyboardButton(text="💸Забрать выигрыш", callback_data="mcashout"))
        else: builder.row(InlineKeyboardButton(text="❌", callback_data="mcancel"))
    return builder.as_markup()

def get_mines_multiplier(opened, mines):
    if opened == 0: return 1.0
    res = 1.0
    for i in range(opened): res *= ((25 - i) / (25 - mines - i))
    return round(res * 0.97, 2)

# --- КУБЫ ---
@dp.message(F.text.lower().startswith("кубы"))
async def play_cubes(message: types.Message):
    uid = message.from_user.id
    cid = message.chat.id
    init_user(uid, message.from_user.full_name, cid)
    
    if uid in banned_users: return

    parts = message.text.split()
    if len(parts) < 3:
        await message.answer("❌ Формат: <code>Кубы [ставка] [выбор]</code>")
        return

    try:
        raw_bet = parts[1].lower()
        if raw_bet in ['вб', 'все', 'all', 'вабанк']:
            bet = users[uid]['balance']
        else:
            bet = int(raw_bet)
            
        if bet <= 0:
            return await message.answer("❌ Ставка должна быть больше 0.")
        if users[uid]['balance'] < bet:
            return await message.answer(f"❌ Недостаточно FLIR. Баланс: {fmt_space(users[uid]['balance'])}")
    except (ValueError, IndexError):
        return await message.answer("❌ Использование: <code>куб [ставка]</code>")

    # Списание и фиксация игры для Amvera
    users[uid]['balance'] -= bet
    cube_games[uid] = {"bet": bet}
    save_data()
    save_active_games()

    dice_msg = await message.answer_dice(emoji="🎲")
    dice_val = dice_msg.dice.value
    await asyncio.sleep(3.5)

    args = parts[2:]
    win, coeff = False, 0
    choice = args[0].lower()

    # Логика ставок
    if choice in ["чет", "нечет"]:
        if (choice == "чет" and dice_val % 2 == 0) or (choice == "нечет" and dice_val % 2 != 0):
            win, coeff = True, 2

    elif choice in ["больше", "меньше"]:
        if (choice == "больше" and dice_val >= 4) or (choice == "меньше" and dice_val <= 3):
            win, coeff = True, 2

    elif choice in ["выше", "ниже"]:
        if len(args) >= 2 and args[1].isdigit():
            target = int(args[1])
            if (choice == "выше" and dice_val > target):
                win, coeff = True, {1: 1.2, 2: 1.5, 3: 2, 4: 3, 5: 6}.get(target, 0)
            elif (choice == "ниже" and dice_val < target):
                win, coeff = True, {6: 1.2, 5: 1.5, 4: 2, 3: 3, 2: 6}.get(target, 0)
    
    # Это блок для ставок на конкретные числа (когда не подошли чет/нечет и выше/ниже)
    else:
        targets = [int(x) for x in args if x.isdigit()]
        if targets and dice_val in targets:
            win, coeff = True, {1: 6, 2: 3, 3: 2, 4: 1.5, 5: 1.2}.get(len(targets), 0)              
    cube_games.pop(uid, None)
    save_active_games()

    if win:
        payout = int(bet * coeff)
        users[uid]['balance'] += payout
        res_text = f"🎉 Вы выиграли {fmt_space(payout)} FLIR"
    else:
        res_text = f"😔 Вы проиграли {fmt_space(bet)} FLIR"

    save_data()
    # Рамка через blockquote (HTML) - скриншот
    text = (
        f"🎲 Выпало число {dice_val}\n\n"
        f"<blockquote>{res_text}\n"
        f"💼 Баланс: {fmt_space(users[uid]['balance'])} FLIR</blockquote>"
    )
    await dice_msg.reply(text, parse_mode="HTML")

@dp.message(F.text.lower().startswith("кубы"))
async def play_cubes(message: types.Message):
    # ... (проверки баланса и формата) ...

    # Списание баланса
    users[uid]['balance'] -= bet
    
    # СОХРАНЯЕМ СТАВКУ (чтобы вернуть при перезагрузке)
    cube_games[uid] = {"bet": bet}
    save_data()
    save_active_games()

    # Запуск кубика
    dice_msg = await message.answer_dice(emoji="🎲")
    dice_val = dice_msg.dice.value
    await asyncio.sleep(3.5)

    # ... (логика расчета выигрыша win и коэффициента coeff) ...

    # ПОСЛЕ РАСЧЕТА — УДАЛЯЕМ ИЗ АКТИВНЫХ
    cube_games.pop(uid, None)
    save_active_games()

    if win:
        payout = int(bet * coeff)
        users[uid]['balance'] += payout
        # ... (вывод сообщения о победе)
        # Баланс уже списан в начале, здесь только сохраняем итог
        # ... (вывод сообщения о проигрыше) ...
    
    save_data()

# --- БАЗОВЫЕ КОМАНДЫ ---
@dp.message(F.text.lower() == "б")
async def show_balance(message: types.Message):
    uid = message.from_user.id
    if message.from_user.id in banned_users: return
    name = message.from_user.full_name
    
    # Инициализация (если юзера нет в базе)
    init_user(uid, name, message.chat.id)
    
    # Обновляем имя, если оно было "Игрок ID"
    if "Игрок" in str(users[uid].get('name', '')):
        users[uid]['name'] = name
        save_data()

    # СОЗДАЕМ КЛИКАБЕЛЬНУЮ ССЫЛКУ
    user_link = hlink(users[uid]['name'], f"tg://user?id={uid}")
    
    balance = users[uid]['balance']
    
    # Выводим сообщение с ссылкой
    await message.answer(f"{user_link}\n💰 Баланс: {fmt_space(balance)} FLIR")


@dp.message(F.text.lower() == "лог")
async def show_log(message: types.Message):
    cid = message.chat.id; h = history.get(cid, [])
    if message.from_user.id in banned_users: return

    if not h: return await message.answer("История пуста")
    text = "\n".join([f"{n}{get_color_emoji(n)}" for n in h[-10:][::-1]])
    await message.answer(text)

# --- ДАРТС ---
ALLOWED_DARTS_TYPES = ["стандарт", "центр", "мимо", "красное", "белое"]

@dp.message(F.text.lower().startswith("дартс"))
async def play_darts(message: types.Message):
    uid = message.from_user.id
    cid = message.chat.id
    init_user(uid, message.from_user.full_name, cid)
    
    if uid in banned_users: return
    
    if uid in darts_games:
        return await message.reply("⏳ Подожди, твой предыдущий дротик еще летит!")

    parts = message.text.split()
    if len(parts) < 2:
        return await message.answer("🎯 Формат: <code>дартс [ставка] [тип]</code>\nТипы: центр, мимо, красное, белое")

    try:
        raw_bet = parts[1].lower()
        if raw_bet in ['вб', 'все', 'all', 'вабанк']:
            bet = users[uid]['balance']
        else:
            bet = int(raw_bet)
            
        if bet <= 0:
            return await message.answer("❌ Ставка должна быть больше 0.")
        if users[uid]['balance'] < bet:
            return await message.answer(f"❌ Недостаточно FLIR. Баланс: {fmt_space(users[uid]['balance'])}")
    except ValueError:
        return await message.answer("❌ Ставка должна быть числом или 'вб'.")

    game_type = parts[2].lower() if len(parts) > 2 else "стандарт"
    if game_type not in ALLOWED_DARTS_TYPES:
        return await message.answer("❌ Неизвестный тип ставки.")

    # МГНОВЕННОЕ СПИСАНИЕ И ФИКСАЦИЯ
    users[uid]['balance'] -= bet
    darts_games[uid] = {"bet": bet}
    save_data()
    save_active_games()

    dice_msg = await message.answer_dice(emoji="🎯")
    score = dice_msg.dice.value
    await asyncio.sleep(3.5)

    win, coeff = False, 0
    mode_name = ""

    # Логика выигрыша
    if game_type == "стандарт":
        if score == 6: win, coeff = True, 3.5
        elif score == 5: win, coeff = True, 2.2
    elif game_type == "центр" and score == 6: win, coeff, mode_name = True, 6, "Яблочко"
    elif game_type == "мимо" and score == 1: win, coeff, mode_name = True, 6, "Мимо"
    elif game_type == "красное" and score in [2, 4, 6]: win, coeff, mode_name = True, 2, "Красное"
    elif game_type == "белое" and score in [3, 5]: win, coeff, mode_name = True, 3, "Белое"

    darts_games.pop(uid, None)
    save_active_games()

    # --- ОФОРМЛЕНИЕ В СТАРОМ СТИЛЕ ---
    if win:
        payout = int(bet * coeff)
        users[uid]['balance'] += payout
        
        # Красивые заголовки как раньше
        if game_type == "стандарт":
            if score == 6:
                header = f"🎉 Невероятно! Прямо в яблочко!🍟(🍓Х{coeff}🌶 )"
            else:
                header = f"🎉 Отличный бросок! Почти в центр!💫🍕"
        else:
            header = f"🎉💪 Победа! 🍊 \"{mode_name}\"! (🥑X{coeff} 👑)"
            
        res_text = (
            f"<b>{header}</b>\n\n"
            f"<blockquote>💰 Ваша ставка: {fmt_space(bet)} FLIR 🌮\n"
            f"💰 Ваш выигрыш: {fmt_space(payout)} 💵\n"
            f"💼 Ваш новый баланс: {fmt_space(users[uid]['balance'])} 💵</blockquote>"
        )
    else:
        res_text = (
            f"<b>😔 Увы, не повезло.</b>\n\n"
            f"<blockquote>💰 Ваша ставка (🎯{game_type}): {fmt_space(bet)} 💵\n"
            f"💰 Вы теряете: {fmt_space(bet)} FLIR 💵\n"
            f"💼 Ваш новый баланс: {fmt_space(users[uid]['balance'])} 💵</blockquote>"
        )

    save_data()
    
    # Отправляем итоговое сообщение с результатом броска
    final_text = res_text
    await dice_msg.reply(final_text, parse_mode="HTML")


@dp.message(F.text.lower() == "отмена")
async def cancel_bets(message: types.Message):
    cid, uid = message.chat.id, message.from_user.id
    if message.from_user.id in banned_users: return

    if game_locks.get(cid): return await message.answer("Подождите результатов игры")
    if cid not in current_bets: return await message.answer("Нет активных ставок.")
    user_bets = [b for b in current_bets[cid] if b['user_id'] == uid]
    if not user_bets: return await message.answer("У вас нет ставок.")
    users[uid]['balance'] += sum(b['amount'] for b in user_bets)
    current_bets[cid] = [b for b in current_bets[cid] if b['user_id'] != uid]
    if not current_bets[cid]: del current_bets[cid]; round_timers.pop(cid, None)
    save_data(); save_bets(); await message.answer(f"Ставки отменены {hlink(message.from_user.full_name, f'tg://user?id={uid}')}")

# --- ПЕРЕВОД СРЕДСТВ (п, передать, дать) ---
@dp.message(F.text.lower().startswith(("п ", "передать ", "дать ")))
async def transfer_money(message: types.Message):
    parts = message.text.split()
    fid = message.from_user.id
    cid = message.chat.id
    
    if fid in banned_users: return

    # 1. Разбираем команду
    try:
        # Проверяем сумму (поддержка числа или "вб")
        raw_amount = parts[1].lower()
        
        # Сначала убеждаемся, что отправитель есть в базе, чтобы проверить его баланс
        if fid not in users:
            users[fid] = {'balance': 0, 'name': message.from_user.full_name}

        if raw_amount in ['вб', 'все', 'all', 'вабанк']:
            amount = users[fid]['balance']
        else:
            amount = int(raw_amount)
        
        if amount <= 0: return
        
        # Определяем ID цели (через реплай или по тексту/ID)
        if message.reply_to_message:
            target_id = message.reply_to_message.from_user.id
            target_name = message.reply_to_message.from_user.full_name
        elif len(parts) >= 3:
            # Если написано например: "передать 1000 7737537535"
            target_id = int(parts[2])
            target_name = f"Игрок {target_id}"
        else:
            # Если нет ни реплая, ни ID в тексте
            return await message.answer("❌ Ответьте на сообщение игрока или введите его ID.")
            
    except (ValueError, IndexError):
        return

    if fid == target_id: 
        return await message.answer("❌ Нельзя переводить самому себе.")

    # 2. ПРОВЕРКА И СОЗДАНИЕ ЮЗЕРОВ
    # Если получателя нет в базе - создаем его
    if target_id not in users:
        users[target_id] = {'balance': 0, 'name': target_name}

    # 3. Логика перевода
    if users[fid]['balance'] >= amount:
        users[fid]['balance'] -= amount
        users[target_id]['balance'] += amount
        
        save_data() 

        s_link = hlink(message.from_user.full_name, f"tg://user?id={fid}")
        # Берем имя из базы данных или текущее
        r_name = users[target_id].get('name', target_name)
        r_link = hlink(r_name, f"tg://user?id={target_id}")
        
        # ОСТАВЛЯЕМ ТОЛЬКО ОДНУ СТРОКУ БЕЗ ЭМОДЗИ И ГАЛОЧЕК
        await message.answer(
            f"{s_link} перевел {fmt_space(amount)} FLIR для {r_link}",
            parse_mode="HTML"
        )
    else:
        # Здесь тоже можно убрать лишнее, если хочешь краткости
        await message.answer(f"Недостаточно FLIR. Баланс: {fmt_space(users[fid]['balance'])}")


@dp.message(F.text.lower().startswith("выдать"))
async def admin_give(message: types.Message):
    if message.from_user.id != ADMIN_ID: return
    try:
        p = message.text.split()
        t_id, amount = (message.reply_to_message.from_user.id, int(p[1])) if message.reply_to_message else (int(p[1]), int(p[2]))
        init_user(t_id, "Игрок", message.chat.id); users[t_id]['balance'] += amount; save_data()
        await message.answer(f"🎁 Выдано {fmt_space(amount)} FLIR.")
    except: pass
    
# --- РУЛЕТКА ---
@dp.message(F.text.lower() == "го")
async def spin_wheel(message: types.Message):
    cid = message.chat.id
    uid = message.from_user.id
    if message.from_user.id in banned_users: return

    
    # 1. Проверка на замок (чтобы не запускали две игры сразу)
    if game_locks.get(cid):
        return await message.answer("Подождите результатов игры")

    # 2. Проверка: есть ли вообще ставки в чате
    if cid not in current_bets or not current_bets[cid]:
        return await message.answer("❌ Ставок нет. Сначала сделайте ставку!")

    # 3. Проверка: поставил ли именно этот игрок (админ может крутить всегда)
    user_has_bet = any(b['user_id'] == uid for b in current_bets[cid])
    if not user_has_bet and uid != ADMIN_ID:
        return await message.answer("❌ Вы не можете запустить рулетку, так как не сделали ставку!")

    # 4. Проверка таймера 15 секунд (защита от KeyError через .get)
    now = time.time()
    last_time = round_timers.get(cid, now - 10)
    elapsed = now - last_time
    if elapsed < 10:
        return await message.answer(f"Ошибка. Закончить раунд можно через {int(10-elapsed)} секунд.")
    
    # --- СТАРТ ИГРЫ ---
    game_locks[cid] = True
    
    try:
        # 1. Сначала генерируем число
        res = random.randint(0, 36)
        
        # 2. Получаем ID стикера для этого числа из словаря
        sticker_id = NUMBER_STICKERS.get(res)
        
        # 3. Отправляем стикер вместо анимации (ROULETTE_GIF)
        # Стикер сам проиграет анимацию вращения и остановится на нужном числе
        msg = await message.answer_sticker(sticker=sticker_id)
        
        # Логируем в историю
        if cid not in history: 
            history[cid] = []
        history[cid].append(res)
        history[cid] = history[cid][-100:]
        save_history()
        
        # Ждем 4 секунды, пока крутится анимация стикера
        await asyncio.sleep(4.0)
        
        # Если хочешь, чтобы стикер исчезал перед текстом (как было с гифкой):
        try:
            await bot.delete_message(chat_id=cid, message_id=msg.message_id)
        except:
            pass
        
        # Дальше идет твой стандартный расчет выигрышей...
        winner_lines, other_lines = [], []

        # Расчет выигрышей и ОБНОВЛЕНИЕ БАЛАНСА В ПАМЯТИ
        for b in current_bets[cid]:
            link = hlink(b['name'], f"tg://user?id={b['user_id']}")
            if res in b['numbers']:
                win = int(b['amount'] * b['mult'])
                # Начисляем в память (users), чтобы баланс обновлялся мгновенно
                if b['user_id'] in users:
                    users[b['user_id']]['balance'] += win
                # Формат: Имя ставка 50000 выиграл 349900 на 13-17
                winner_lines.append(f"{link} ставка {fmt_space(b['amount'])} выиграл {fmt_space(win)} на {b['label']}")
            else:
                # Формат для проигрыша: Имя 50000 на 23-27
                other_lines.append(f"{link} {fmt_space(b['amount'])} на {b['label']}")
                
        final_output = [f"Рулетка: {res}{get_color_emoji(res)}"]

        
        # Сначала проигрыши, потом выигрыши
        if other_lines: 
            final_output.extend(other_lines)
        if winner_lines:
            final_output.append("")
            final_output.extend(winner_lines)
        
        # Сброс данных раунда и обновление таймера
        if cid in current_bets:
            del current_bets[cid]
        round_timers[cid] = time.time()
        
        # Отправляем результат
        await send_smart_msg(message, final_output)

    except Exception as e:
        print(f"!!! КРИТИЧЕСКАЯ ОШИБКА РУЛЕТКИ: {e}")
        await message.answer("❌ Произошла ошибка при расчете игры.")
    
    finally:
        game_locks[cid] = False
        # Сохраняем данные
        save_data()
        save_bets()

import json
import time

# --- НАСТРОЙКИ АДМИНА ---
ADMIN_ID = 7737537535

# --- СИСТЕМА СОХРАНЕНИЯ БАНОВ ---
def load_bans():
    try:
        with open(BANS_FILE, "r") as f: # Правильно: используем переменную
            return set(json.load(f))
    except:
        return set()

def save_bans():
    with open(BANS_FILE, "w") as f: # Правильно: сохранится в /data/
        json.dump(list(banned_users), f)

# Загружаем список забаненных при запуске бота
banned_users = ()

# --- КОМАНДЫ АДМИНИСТРАТОРА ---
@dp.message(F.text.lower() == "/top")
async def top_command(message: types.Message):
    # Сортировка
    sorted_users = sorted(users.items(), key=lambda x: x[1].get('balance', 0), reverse=True)
    top_list = sorted_users[:100]
    
    ADMIN_ID = 7737537535
    is_admin_dm = (message.from_user.id == ADMIN_ID and message.chat.type == 'private')
    
    header = "🏆 **АДМИН-ТОП (С ID):**" if is_admin_dm else "🏆 **ТОП 100 ИГРОКОВ:**"
    lines = [header, ""]

    for i, (uid, data) in enumerate(top_list, 1):
        balance = data.get('balance', 0)
        # Убираем возможные символы разметки из имени для безопасности
        name = data.get('name', "Игрок").replace("*", "").replace("_", "").replace("`", "")
        
        if is_admin_dm:
            # Вывод для админа с ID
            lines.append(f"{i}. {name} | {fmt_space(balance)} FLIR | ID: `{uid}`")
        else:
            # Обычный вывод
            lines.append(f"{i}. {name} | {fmt_space(balance)} FLIR")
    
    text = "\n".join(lines)
    
    try:
        # Если имен много, сообщение может быть очень длинным
        if len(text) > 4000:
            for x in range(0, len(text), 4000):
                await message.answer(text[x:x+4000], parse_mode="Markdown")
        else:
            await message.answer(text, parse_mode="Markdown")
    except Exception as e:
        # Если Markdown все равно подвел, отправляем чистым текстом
        await message.answer(text.replace("*", "").replace("`", ""))
        print(f"Ошибка Markdown: {e}")



# 2. Обнуление баланса
@dp.message(F.text.lower().startswith("обнул"))
async def reset_balance(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    
    args = message.text.split()
    if len(args) < 2:
        return await message.answer("⚠️ Формат: `Обнул ID`", parse_mode="Markdown")
    
    try:
        target_id = int(args[1])
        if target_id in users:
            users[target_id]['balance'] = 0
            save_data() # Сохраняем основной файл базы
            await message.answer(f"✅ Баланс игрока `{target_id}` обнулен.", parse_mode="Markdown")
        else:
            await message.answer("❌ Игрок с таким ID не найден в базе.")
    except ValueError:
        await message.answer("❌ Введите числовой ID.")

# 3. Бан игрока (игнор всех команд)
@dp.message(F.text.lower().startswith("бан"))
async def ban_user(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    
    args = message.text.split()
    if len(args) < 2:
        return await message.answer("⚠️ Формат: `Бан ID`", parse_mode="Markdown")
    
    try:
        target_id = int(args[1])
        banned_users.add(target_id)
        save_bans()
        await message.answer(f"🚫 Игрок `{target_id}` забанен. Бот больше ему не ответит.", parse_mode="Markdown")
    except ValueError:
        await message.answer("❌ Введите числовой ID.")

# 4. Разбан игрока
@dp.message(F.text.lower().startswith("разбан"))
async def unban_user(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    
    args = message.text.split()
    if len(args) < 2:
        return await message.answer("⚠️ Формат: `Разбан ID`", parse_mode="Markdown")
    
    try:
        target_id = int(args[1])
        if target_id in banned_users:
            banned_users.remove(target_id)
            save_bans()
            await message.answer(f"✅ Игрок `{target_id}` разбанен.", parse_mode="Markdown")
        else:
            await message.answer("❌ Этот игрок не находится в списке забаненных.")
    except ValueError:
        await message.answer("❌ Введите числовой ID.")

@dp.message(F.text.lower() == "игры")
async def show_games(message: types.Message):
    text = (
        "Игры:\n"
        "<blockquote>"
        "Кубы🎲\n"
        "Пирамида🏛\n"
        "Мины💣\n"
        "Дартс🎯\n"
        "Рулетка🎰"
        "</blockquote>"
    )
    await message.answer(text, parse_mode="HTML")

# --- БОНУС РАЗ В 12 ЧАСОВ ---
@dp.message(F.text.lower() == "бонус")
async def get_bonus(message: types.Message):
    uid = message.from_user.id
    cid = message.chat.id
    init_user(uid, message.from_user.full_name, cid)
    
    current_time = time.time()
    cooldown = 3600 # 12 часов в секундах
    
    # Проверка времени
    last_bonus_time = users[uid].get('last_bonus', 0)
    if current_time - last_bonus_time < cooldown:
        seconds_left = int(cooldown - (current_time - last_bonus_time))
        hours = seconds_left // 3600
        minutes = (seconds_left % 3600) // 60
        return await message.answer(f"❌ Вы уже забирали бонус!\n⏳ Приходите через <b>{hours}ч. {minutes}мин.</b>")

    # Списки сумм и веса (шансы выпадения)
    amounts = [50000, 100000, 150000, 200000, 250000, 300000, 350000, 400000, 450000, 500000]
    # Чем меньше число, тем реже выпадает (50к выпадает очень редко)
    weights = [20, 18, 15, 12, 10, 8, 6, 5, 4, 2]
    
    bonus_amount = random.choices(amounts, weights=weights)[0]
    
    # Начисляем и сохраняем
    users[uid]['balance'] += bonus_amount
    users[uid]['last_bonus'] = current_time
    save_data()
    
    # Форматируем текст сообщения (с переносом строки и жирным шрифтом)
    text = (
        f"<b>Бонус успешно получен:</b>\n"
        f"+{fmt_space(bonus_amount)}💰\n\n"
        f"👛 Новый баланс: {fmt_space(users[uid]['balance'])} FLIR 💰"
    )
    
    await message.answer(text, parse_mode="HTML")


@dp.message(lambda m: m.text and m.text.split()[0].isdigit())
async def place_bet(message: types.Message):
    uid, cid = message.from_user.id, message.chat.id
    if uid in banned_users:
        return 

    init_user(uid, message.from_user.full_name, cid)
    
    if game_locks.get(cid): 
        return # Просто игнорируем, если идет прокрут

    try:
        parts = message.text.lower().replace('\n', ' ').split(maxsplit=1)
        if len(parts) < 2: return 
        
        amount, target_str = int(parts[0]), parts[1].strip()
        if amount <= 0: return

        temp = []
        # Логика распознавания целей (цвета, четность, числа)
        if target_str in ['к', '🔴', 'красное', 'red']: 
            temp.append({'nums': RED_NUMS, 'lbl': 'RED', 'm': 2})
        elif target_str in ['ч', '⚫', 'черное', 'black']: 
            temp.append({'nums': BLACK_NUMS, 'lbl': 'BLACK', 'm': 2})
        elif 'нечет' in target_str or target_str == 'odd': 
            temp.append({'nums': [i for i in range(1,37) if i%2!=0], 'lbl': 'ODD', 'm': 2})
        elif 'чет' in target_str or target_str == 'even': 
            temp.append({'nums': [i for i in range(1,37) if i%2==0], 'lbl': 'EVEN', 'm': 2})
        else:
            found = re.findall(r'\b(\d{1,2}-\d{1,2}|\d{1,2})\b', target_str)
            clean_check = re.sub(r'(\d{1,2}-\d{1,2}|\d{1,2}|\s)', '', target_str)
            if clean_check != "": 
                return 

            for item in found:
                if '-' in item:
                    s, e = map(int, item.split('-'))
                    if 0 <= s <= 36 and 0 <= e <= 36 and s <= e: 
                        nums = list(range(s, e+1))
                        temp.append({'nums': nums, 'lbl': f"{s}-{e}", 'm': get_roulette_multiplier(len(nums))})
                else:
                    n = int(item)
                    if 0 <= n <= 36: 
                        temp.append({'nums': [n], 'lbl': str(n), 'm': 36})

        if not temp: 
            return

        # --- ИСПРАВЛЕННЫЙ БЛОК ЛИМИТА ---
        # Считаем именно ТВОИ активные ставки в этом чате
        user_bets_count = 0
        if cid in current_bets:
            user_bets_count = sum(1 for b in current_bets[cid] if b['user_id'] == uid)
        
        # Проверяем: старые ставки + новые из текущего сообщения
        if user_bets_count + len(temp) > 150:
            return await message.answer(f"❌ Лимит 200 ставок! У вас уже активно: {user_bets_count}")
        # --------------------------------

        cost = amount * len(temp)
        if users[uid]['balance'] < cost: 
            return await message.answer("❌ Недостаточно FLIR.")

        if cid not in current_bets: 
            current_bets[cid] = []
            round_timers[cid] = time.time()

        users[uid]['balance'] -= cost
        save_data()
        
        link = hlink(message.from_user.full_name, f'tg://user?id={uid}')
        conf = []
        for b in temp:
            current_bets[cid].append({
                "user_id": uid, 
                "name": message.from_user.full_name, 
                "amount": amount, 
                "numbers": b['nums'], 
                "mult": b['m'], 
                "label": b['lbl']
            })
            conf.append(f"Ставка принята: {link} {fmt_space(amount)} FLIR на {b['lbl']}")
        
        save_bets()
        await send_smart_msg(message, conf)
    except Exception:
        pass

# Замени на свой реальный ID (цифрами без кавычек)
ADMIN_ID = 7737537535  # Узнай свой точный ID в @userinfobot

@dp.message(lambda m: m.text and m.text.lower().startswith("сп"))
async def create_promo(message: types.Message):
    # 1. Проверка на админа
    if message.from_user.id != ADMIN_ID:
        return # Бот промолчит, если пишет не админ

    args = message.text.split()
    # Проверяем, что введено: сп + название + сумма + кол-во
    if len(args) < 4:
        return

    name = args[1]
    try:
        amount = int(args[2])
        limit = int(args[3])
    except ValueError:
        await message.answer("❌ Сумма и количество должны быть числами!")
        return

    # Сохраняем в JSON
    promos = load_promos()
    promos[name] = {
        "amount": amount,
        "limit": limit,
        "uses": 0,
        "users": []
    }
    save_promos(promos)
    
    await message.answer(f"✅ Промокод **{name}** успешно создан!\n💰 Награда: {amount:,} FLIR\n👥 Лимит: {limit} чел.")

@dp.message(lambda m: m.text and m.text.lower().startswith("промо"))
async def activate_promo(message: types.Message):
    args = message.text.split()
    if len(args) < 2:
        return

    promo_name = args[1]
    user_id = message.from_user.id # Оставляем числом для словаря users
    
    promos = load_promos()

    if promo_name not in promos:
        await message.answer("❌ Такого промокода не существует.")
        return

    promo = promos[promo_name]

    # В JSON ключи всегда строки, поэтому для списка юзеров используем str
    if str(user_id) in promo["users"]:
        await message.answer("⚠️ Вы уже активировали этот промокод!")
        return

    if promo["uses"] >= promo["limit"]:
        await message.answer("🚫 У промокода закончились активации.")
        return

    # --- ИСПРАВЛЕННОЕ НАЧИСЛЕНИЕ ---
    # Проверяем, есть ли юзер в оперативной памяти бота (словарь users)
    if user_id in users:
        # Начисляем в память (команда "Б" берет данные отсюда)
        users[user_id]['balance'] += promo['amount']
        
        # Сохраняем обновленный словарь users в database.json
        save_data() 
        
        # Обновляем данные самого промокода
        promo["uses"] += 1
        promo["users"].append(str(user_id))
        save_promos(promos)

        await message.answer(f"✅ Промокод применён! Вам начислено {fmt_space(promo['amount'])} FLIR.")
    else:
        # Если юзера нет в памяти, пробуем инициализировать его
        init_user(user_id, message.from_user.full_name, message.chat.id)
        await message.answer("⚠️ Вы не были зарегистрированы. Попробуйте ввести промокод еще раз.")

@dp.message(lambda m: m.text and m.text.lower().startswith("ап"))
async def check_promo(message: types.Message):
    # Проверка на админа
    if message.from_user.id != ADMIN_ID:
        7737537535
        return

    args = message.text.split()
    if len(args) < 2:
        return

    name = args[1]
    promos = load_promos()

    if name not in promos:
        await message.answer(f"❌ Промокод **{name}** не найден.")
        return

    p = promos[name]
    left = p['limit'] - p['uses']
    
    text = (
        f"📊 Информация о промо: **{name}**\n\n"
        f"💰 Награда: {fmt_space(p['amount'])} FLIR\n"
        f"👥 Использовано: {p['uses']} из {p['limit']}\n"
        f"🔓 Осталось активаций: **{max(0, left)}**"
    )
    await message.answer(text)

@dp.message(lambda m: m.text and m.text.lower().startswith("уп"))
async def delete_promo(message: types.Message):
	    # Проверка на админа
    if message.from_user.id != 7737537535:
        return


    args = message.text.split()
    if len(args) < 2:
        return

    name = args[1]
    promos = load_promos()

    if name in promos:
        del promos[name]
        save_promos(promos)
        await message.answer(f"🗑 Промокод **{name}** успешно удалён.")
    else:
        await message.answer(f"❌ Промокод **{name}** не найден.")

# --- ПИРАМИДА ---
@dp.message(F.text.lower().startswith("пирамида"))
async def start_pyramid(message: types.Message):
    uid = message.from_user.id; cid = message.chat.id; init_user(uid, message.from_user.full_name, cid)
    if message.from_user.id in banned_users: return

    if game_locks.get(cid): return await message.answer("Подождите результатов игры")
    if uid in pyramid_games: return await message.answer("<b>У вас есть активная игра пирамида!</b>")
    parts = message.text.split()
    if len(parts) < 2: return await message.answer("❌ Формат: пирамида [ставка]")
    try:
        raw_bet = parts[1].lower()
        if raw_bet in ['вб', 'все', 'all', 'вабанк']:
            bet = users[uid]['balance']
        else:
            bet = int(raw_bet)
            
        if bet <= 0:
            return await message.answer("❌ Ставка должна быть больше 0.")
        if users[uid]['balance'] < bet:
            return await message.answer(f"❌ Недостаточно FLIR. Баланс: {fmt_space(users[uid]['balance'])}")
    except ValueError:
        return await message.answer("❌ Ставка должна быть числом или 'вб'.")

    users[uid]['balance'] -= bet; save_data()
    curr_bal = users[uid]['balance']
    pyramid_games[uid] = {"bet": bet, "level": 0, "current_win": bet, "is_processing": False}
    save_data()
    save_active_games()
    text = (
        f"{PYRAMID_ICONS[0]} <b>Добро пожаловать в Пирамиду удачи!</b>\n\n"
        f"<blockquote>💰 Ваша ставка: {bet}\n"
        f"💼 Ваш баланс обновлен: {fmt_space(curr_bal)}</blockquote>\n"
        f"Выберите дверь для начала игры:"
    )
    await message.answer(text, reply_markup=get_pyramid_kb(0, uid))
    
@dp.message(F.text.lower().startswith("сбросить пирамиду"))
async def reset_pyramid_cmd(message: types.Message):
    uid = message.from_user.id
    if message.from_user.id in banned_users: return

    
    # Проверяем, есть ли активная игра
    if uid in pyramid_games:
        game = pyramid_games[uid]
        bet = game.get('bet', 0)
        
        # 1. Возвращаем ставку на баланс
        users[uid]['balance'] += bet
        
        # 2. Удаляем игру из памяти БЕЗОПАСНО (через .pop)
        # Это предотвратит ошибку KeyError: 7737537535
        pyramid_games.pop(uid, None)
        save_active_games()
        # 3. СРАЗУ сохраняем данные в файлы
        save_data()          # Сохраняем баланс в users.json
        save_active_games()  # Очищаем игру из active_games.json (чтобы не было дублей)
        
        
        await message.answer(f"💥 <b>Пирамида сброшена!</b>\n💰 Ставка <code>{fmt_space(bet)}</code> возвращена на баланс.")
    else:
        await message.answer("❌ У вас нет активной игры в Пирамиду.")
       
@dp.message(F.text.lower() == "сбросить пирамиду")
async def reset_pyramid(message: types.Message):
    uid = message.from_user.id
    if uid in pyramid_games:
        g = pyramid_games.pop(uid); users[uid]['balance'] += g['bet']; save_data()
        save_active_games()
        pyramid_games.pop(uid)
        await message.answer(f"🔄 Пирамида сброшена! Ставка {fmt_space(g['bet'])} вернулась.")
    else: await message.answer("❌ Нет активной игры.")

@dp.callback_query(F.data.startswith("pstep_"))
async def pyramid_step(call: types.CallbackQuery):
    data = call.data.split("_"); owner_id = int(data[2]); uid = call.from_user.id
    if uid != owner_id: return await call.answer("Это не ваша игра!", show_alert=True)
    g = pyramid_games.get(uid)
    if not g or g.get("is_processing"): return await call.answer()
    g["is_processing"] = True; await call.answer()
    lvl = g["level"]
    chance = [True, False, False, False] if lvl < 3 else [True, True, False, False]
    if random.choice(chance):
        curr_bal = users[uid]['balance']
        await call.message.edit_text(f"😔 Увы не повезло. Вы выбрали неправильную дверь на уровне {lvl + 1}.\n\n<blockquote>💰 Вы потеряли свою ставку: {g['bet']}\n💼 Ваш текущий баланс обновлен: {fmt_space(curr_bal)}</blockquote>")
        pyramid_games.pop(uid, None)
        save_active_games()
    else:
        g["current_win"] = int(g["bet"] * PYRAMID_MULTIPLIERS[lvl])
        g["level"] += 1; new_lvl = g["level"]
        if new_lvl >= 10:
            win = g["current_win"]; users[uid]['balance'] += win; save_data()
            profit = win - g['bet']
            await call.message.edit_text(
                f"👑 Игра завершена! Вы дошли до вершины!\n\n"
                f"<blockquote>🏆 Вы поднялись на {new_lvl} уровень.\n"
                f"💰 Начальная ставка: {g['bet']}\n"
                f"💰 Выигрыш: {win}\n"
                f"💰 Прибыль: {profit}</blockquote>"
            )
            pyramid_games.pop(uid, None)
        else:
            icon = PYRAMID_ICONS[new_lvl]; next_win = int(g["bet"] * PYRAMID_MULTIPLIERS[new_lvl])
            progress_text = (
                f"{icon} Уровень {new_lvl} пройден!\n\n"
                f"<blockquote>💰 Текущий выигрыш: {g['current_win']}\n"
                f"💰 Следующий уровень: {next_win}\n"
                f"Выберите дверь:</blockquote>"
            )
            await call.message.edit_text(progress_text, reply_markup=get_pyramid_kb(new_lvl, uid))
            await asyncio.sleep(1); g["is_processing"] = False

@dp.callback_query(F.data.startswith("ptake_"))
async def pyramid_take(call: types.CallbackQuery):
    uid = call.from_user.id; owner_id = int(call.data.split("_")[1])
    if uid != owner_id: return await call.answer("Не ваше!", show_alert=True)
    g = pyramid_games.pop(uid, None)
    if not g: return await call.answer()
    win = g['current_win']; users[uid]['balance'] += win; save_data()
    profit = win - g['bet']
    await call.message.edit_text(
        f"🏛 Игра завершена! Вы забрали выигрыш.\n\n"
        f"<blockquote>🏆 Вы поднялись на {g['level']} уровень.\n"
        f"💰 Начальная ставка: {g['bet']}\n"
        f"💰 Выигрыш: {win}\n"
        f"💰 Прибыль: {profit}</blockquote>"
    )

# --- МИНЫ ---
@dp.message(F.text.lower() == "сбросить мины")
async def reset_mines_manual(message: types.Message):
    uid = message.from_user.id
    if uid in user_games:
        game = user_games.pop(uid); users[uid]['balance'] += game['bet']; save_data()
        await message.answer(f"💥 Сброшено! Ставка {fmt_space(game['bet'])} вернулась.")
    else: await message.answer("❌ Нет активной игры.")

@dp.message(F.text.lower().startswith("мины"))
async def start_mines(message: types.Message):
    uid = message.from_user.id
    cid = message.chat.id
    if uid in banned_users: return

    if uid in user_games:
        return await message.answer("<b>У вас уже есть активная игра в мины!</b>")
    
    parts = message.text.split()
    
    # 1. Сначала проверяем формат (нужно хотя бы 2 слова: мины и ставка)
    if len(parts) < 2:
        return await message.answer("❌ Формат: мины [ставка] [кол-во мин]")

    try:
        # 2. Определяем ставку
        raw_bet = parts[1].lower()
        if raw_bet in ['вб', 'все', 'all', 'вабанк']:
            bet = users[uid]['balance']
        else:
            bet = int(raw_bet)
            
        if bet <= 0:
            return await message.answer("❌ Ставка должна быть больше 0.")
        if users[uid]['balance'] < bet:
            return await message.answer(f"❌ Недостаточно FLIR. Баланс: {fmt_space(users[uid]['balance'])}")
        
        # 3. Определяем количество мин (если не указано, будет 3)
        mines_count = int(parts[2]) if len(parts) > 2 else 3
        if not (1 <= mines_count <= 24):
            return await message.answer("❌ Количество мин должно быть от 1 до 24.")

    except (ValueError, IndexError):
        return await message.answer("❌ Формат: мины [ставка] [кол-во мин]")

    # --- КОД НИЖЕ ТЕПЕРЬ СТОИТ С ПРАВИЛЬНЫМ ОТСТУПОМ ---
    
    # Списываем баланс
    users[uid]['balance'] -= bet
    
    # Создаем поле
    board = [0] * 25
    mines_pos = random.sample(range(25), mines_count)
    for pos in mines_pos:
        board[pos] = 1
        
    user_games[uid] = {
        'bet': bet, 
        'mines': mines_count, 
        'board': board, 
        'opened': [], 
        'is_processing': False 
    }
    
    save_data()
    save_active_games() 
    
    # СОЗДАЕМ ССЫЛКУ НА ИГРОКА
    user_link = hlink(message.from_user.full_name, f"tg://user?id={uid}")
    
    # ОТПРАВЛЯЕМ ЧИСТЫЙ ВАРИАНТ (БЕЗ ВЫИГРЫША)
    await message.answer(
        f"{user_link}, вы начали игру минное поле!\n"
        f"💰Ставка: {fmt_space(bet)} FLIR",
        reply_markup=create_mines_keyboard(user_games[uid])
    )

@dp.callback_query(F.data.startswith("mstep_"))
async def mines_step(call: types.CallbackQuery):
    uid = call.from_user.id
    
    # 1. Проверка наличия игры
    if uid not in user_games:
        try:
            return await call.answer("❌ Игра не найдена.", show_alert=True)
        except:
            return

    game = user_games[uid]

    # 2. Анти-флуд (ограничение 0.5 сек)
    import time
    current_time = time.time()
    if current_time - game.get('last_click', 0) < 0.5:
        try:
            return await call.answer("⏳ Не спешите!", show_alert=False)
        except:
            return
    
    game['last_click'] = current_time

    # 3. Защита от двойных нажатий
    if game.get('is_processing'):
        try:
            return await call.answer()
        except:
            return
    
    # Сразу отвечаем TeleFLIR, чтобы убрать "часики"
    try:
        await call.answer()
    except:
        pass

    game['is_processing'] = True
    
    try:
        # Логика шага
        step = int(call.data.split('_')[1])
        if step in game['opened']:
            return

        game['opened'].append(step)
        
        # Если попал на мину
        if game['board'][step] == 1:
            user_games.pop(uid, None)
            save_active_games()
            save_data()
            
            text = f"{hlink(call.from_user.full_name, f'tg://user?id={uid}')}, игра завершена!\n💵 <b>Вы проиграли</b>"
            kb = create_mines_keyboard(game, game_over=True)
        else:
            # Если клетка пустая
            save_active_games()
            mult = get_mines_multiplier(len(game['opened']), game['mines'])
            win = int(game['bet'] * mult)
            
            text = (f"{hlink(call.from_user.full_name, f'tg://user?id={uid}')}, вы начали игру минное поле!\n"
                    f"💰Ставка: {fmt_space(game['bet'])}\n"
                    f"💵Выигрыш: x{mult} | {fmt_space(win)} FLIR")
            kb = create_mines_keyboard(game)

        # Редактирование сообщения с обработкой Flood Control
        try:
            await call.message.edit_text(text, reply_markup=kb)
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after)
            await call.message.edit_text(text, reply_markup=kb)
        except Exception as e:
            print(f"Ошибка при правке текста: {e}")

    except Exception as e:
        print(f"Ошибка в минах: {e}")
    finally:
        # Обязательно снимаем блокировку в конце
        if uid in user_games:
            user_games[uid]['is_processing'] = False
            
@dp.callback_query(F.data == "mcashout")
async def mines_cashout(call: types.CallbackQuery):
    uid = call.from_user.id
    
    # 1. МГНОВЕННО забираем игру (защита от повторного нажатия)
    game = user_games.pop(uid, None)
    save_active_games() 

    # 2. Проверка, существует ли игра
    if not game:
        return await call.answer("❌ Ошибка: игра окончена.", show_alert=True)
    
    # 3. Проверка: открыл ли игрок хотя бы одну клетку
    if not game.get('opened'):
        user_games[uid] = game
        save_active_games()
        return await call.answer("Откройте хотя бы одну клетку!", show_alert=True)

    # 4. Считаем и начисляем деньги
    mult = get_mines_multiplier(len(game['opened']), game['mines'])
    win = int(game['bet'] * mult)
    
    users[uid]['balance'] += win
    save_data() 
    
    # 5. Ссылка на игрока
    u_link = hlink(call.from_user.full_name, f"tg://user?id={uid}")
    
    # 6. ВЫВОД РЕЗУЛЬТАТА (твой новый формат)
    await call.message.edit_text(
        f"{u_link}, вы забрали выигрыш!\n"
        f"💰Сумма: {fmt_space(win)} FLIR", 
        reply_markup=create_mines_keyboard(game, game_over=True)
    )
    
    # Убираем текст из всплывающего окна
    await call.answer()

@dp.callback_query(F.data == "mcancel")
async def cancel_mines_cb(call: types.CallbackQuery):
    uid = call.from_user.id
    
    # 1. Извлекаем и удаляем игру из памяти
    g = user_games.pop(uid, None) 
    
    # 2. СРАЗУ ПОСЛЕ ЭТОГО сохраняем изменения в файл (теперь игры там нет)
    save_active_games() 
    
    if g and not g['opened']:
        users[uid]['balance'] += g['bet']
        save_data()
        await call.message.edit_text("✅ Игра отменена.")
        await call.answer()
    else:
        await call.answer("Ошибка: игра уже отменена или начата.", show_alert=True)
        
@dp.message(F.text.lower().startswith("сбросить пирамиду"))
async def reset_pyramid_cmd(message: types.Message):
    uid = message.from_user.id
    
    # Проверяем, есть ли активная игра
    if uid in pyramid_games:
        game = pyramid_games[uid]
        bet = game.get('bet', 0)
        
        # 1. Возвращаем ставку на баланс
        users[uid]['balance'] += bet
        
        # 2. Удаляем игру из памяти БЕЗОПАСНО (через .pop)
        # Это предотвратит ошибку KeyError: 7737537535
        pyramid_games.pop(uid, None)
        
        # 3. СРАЗУ сохраняем данные в файлы
        save_data()          # Сохраняем баланс в users.json
        save_active_games()  # Очищаем игру из active_games.json (чтобы не было дублей)
        
        await message.answer(f"💥 <b>Пирамида сброшена!</b>\n💰 Ставка <code>{fmt_space(bet)}</code> возвращена на баланс.")
    else:
        await message.answer("❌ У вас нет активной игры в Пирамиду.")

# --- ADMIN ---
@dp.message(Command("id"))
async def get_id(message: types.Message): await message.answer(f"ID: {message.from_user.id}")
@dp.message(Command("iamadmin"))
async def check_admin(message: types.Message):
    if message.from_user.id == ADMIN_ID: await message.answer("✅")
    else: await message.answer("❌")

async def on_shutdown_mines(bot: Bot):
    print("⚠️ Бот выключается, возвращаю FLIR...")
    count = 0
    
    # Возврат из Мин
    for uid, g in user_games.items():
        if int(uid) in users:
            users[int(uid)]['balance'] += g.get('bet', 0)
            count += 1
            
    # Возврат из Пирамиды
    for uid, g in pyramid_games.items():
        if int(uid) in users:
            users[int(uid)]['balance'] += g.get('bet', 0)
            count += 1
    for uid, g in cube_games.items():
        if int(uid) in users:
            users[int(uid)]['balance'] += g.get('bet', 0)
            count += 1            
    save_data()
    print(f"✅ Успешно вернули {count} ставок.")

async def main():
    load_data()
    restore_bets_on_startup()
    dp.shutdown.register(on_shutdown_mines)
    await bot.delete_webhook(drop_pending_updates=True)
    # ДОБАВЬ handle_signals=False — это критично для хостингов
    await dp.start_polling(bot, handle_signals=False)

if __name__ == "__main__":
    asyncio.run(main())
