import asyncio
import json
import logging
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

from aiohttp import web
from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    WebAppInfo,
)

# ================= НАСТРОЙКИ =================
BOT_TOKEN = "9281747041:AAFUIbPxeJiTPmJdUk0h8lGYU45-H_1-cPU"
ADMIN_ID = 1122247879
WEBAPP_URL = "https://89-125-129-166.sslip.io"
MANAGER_USERNAME = "KOSMOS1_SH0P1_BOT"  # <-- Поменяй на свой личный username в Telegram (без @)
PORT = 8080

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "shop.db"
IMAGES_DIR = BASE_DIR / "images"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("kosmos_shop")

# ================= КАТАЛОГ (АКТУАЛЬНОЕ НАЛИЧИЕ) =================
INITIAL_CATALOG = [
    # ---------- ПОДЫ (20 шт.) ----------
    {
        "category": "pods",
        "name": "Vaporesso XROS 5 Mini",
        "price": 1300,
        "buy_price": 920,
        "badge": "🔥 Хит",
        "image": "XROS5mini1",
        "variants": [
            ("Зелёный", 1),
            ("Синий", 2),
            ("Голубой", 2),
            ("Фиолетовый", 2),
            ("Нежно-голубой", 2),
        ],
    },
    {
        "category": "pods",
        "name": "Vaporesso XROS 6 Mini",
        "price": 1500,
        "buy_price": 990,
        "badge": "✨ Новинка",
        "image": "XROS6mini",
        "variants": [
            ("Светло-голубой / серый", 1),
            ("Оранжевый", 2),
            ("Зелёный мятный", 1),
        ],
    },
    {
        "category": "pods",
        "name": "Vaporesso XROS 5",
        "price": 1900,
        "buy_price": 1380,
        "badge": "🔥 Хит",
        "image": "XROS5",
        "variants": [
            ("Фиолетовый", 1),
            ("Нежно-розовый", 1),
            ("Мятный", 1),
            ("Красный", 1),
        ],
    },
    {
        "category": "pods",
        "name": "Vaporesso XROS 6",
        "price": 2000,
        "buy_price": 1450,
        "badge": "✨ Новинка",
        "image": "XROS6",
        "variants": [
            ("Серый", 1),
            ("Коричневый", 1),
            ("Нежно-манговый / персиковый", 1),
        ],
    },
    # ---------- ЖИДКОСТИ (71 шт.) ----------
    {
        "category": "liquids",
        "name": "Annima Love 80 мг",
        "price": 400,
        "buy_price": 245,
        "badge": "🔥 Хит",
        "image": "ANIMMA80mg",
        "variants": [
            ("Малина", 1),
            ("Апельсин", 1),
            ("Клубника", 1),
            ("Банан", 1),
            ("Фруктовый энергетик", 1),
            ("Фруктовый тик-так", 1),
            ("Апельсин-вишня", 1),
            ("Яблоки", 1),
            ("Яблочный лимонад", 1),
            ("Ягодная жвачка", 1),
            ("Арбузный смузи", 1),
            ("Red Bull с ананасом", 1),
            ("Розовый лимонад", 1),
            ("Чернично-малиновые червячки", 1),
            ("Клубничный коктейль", 1),
            ("Груша-малина-газировка", 1),
        ],
    },
    {
        "category": "liquids",
        "name": "Злая Лабуба 70 мг",
        "price": 400,
        "buy_price": 210,
        "badge": "🔥 Хит",
        "image": "labuba",
        "variants": [
            ("Лесные ягоды", 2),
            ("Киви-малина", 2),
            ("Клубника-киви", 1),
            ("Мятная жвачка", 1),
            ("Виноград-клубника", 1),
            ("Клубника-персик", 1),
            ("Виноград-малина", 1),
            ("Земляничные червячки", 1),
            ("Арбуз-земляника", 1),
            ("Арбуз-малина", 1),
            ("Клубничная жвачка", 1),
            ("Фруктовые леденцы", 1),
            ("Холодный виноград", 1),
        ],
    },
    {
        "category": "liquids",
        "name": "Злая Монашка 80 мг Heart",
        "price": 400,
        "buy_price": 260,
        "badge": "🔥 Хит",
        "image": "monashka",
        "variants": [
            ("Ягодная жвачка", 1),
            ("Жвачка с киви и малиной", 1),
            ("Цитрусовый бум", 1),
            ("Земляника-черника", 1),
            ("Хуба Буба с кислым яблоком", 1),
            ("Арбуз-жвачка-дыня", 1),
            ("Жвачка с кислой малиной", 1),
            ("Вишнёвый тик-так", 1),
            ("Кислая мармеладная лента", 1),
            ("Виноградный Skittles", 1),
            ("Смородиновый холодок", 1),
            ("Чупа-чупс с колой", 1),
            ("Ежевика-виноград Mentos", 1),
            ("Кислый земляничный Чупа-чупс", 1),
            ("Арбузная конфета", 1),
        ],
    },
    {
        "category": "liquids",
        "name": "Скала 50 мг",
        "price": 400,
        "buy_price": 210,
        "badge": "🔥 Хит",
        "image": "SKALA50MG",
        "variants": [
            ("Лимонад со льдом", 2),
            ("Эрл Грей со льдом", 2),
            ("Тархун со льдом", 1),
            ("Кактус со льдом", 1),
            ("Дыня со льдом", 1),
            ("Манго со льдом", 1),
            ("Яблоко со льдом", 1),
            ("Ментол со льдом", 1),
        ],
    },
    {
        "category": "liquids",
        "name": "DUALL 50 мг",
        "price": 400,
        "buy_price": 190,
        "badge": "",
        "image": "duall",
        "variants": [
            ("Манго-Апельсин", 4),
        ],
    },
    {
        "category": "liquids",
        "name": "Подонки Подгон 50 мг",
        "price": 400,
        "buy_price": 165,
        "badge": "🔥 Хит",
        "image": "podonki_podgon",
        "variants": [
            ("Ментол-мята", 3),
        ],
    },
    {
        "category": "liquids",
        "name": "Подонки & Isterika 70 мг",
        "price": 450,
        "buy_price": 210,
        "badge": "✨ Новинка",
        "image": "podonki_podgon",
        "variants": [
            ("Вотермелон", 1),
            ("Оушен Кенди", 1),
            ("Ласт Хаб Кола-Сода-Лёд", 1),
        ],
    },
    {
        "category": "liquids",
        "name": "Catskill Экстра 50 мг",
        "price": 400,
        "buy_price": 250,
        "badge": "✨ Новинка",
        "image": "catskill",
        "variants": [
            ("Манго-персик-апельсин", 1),
            ("Лимон-персик-лёд", 1),
        ],
    },
    {
        "category": "liquids",
        "name": "Подонки Crew 80 мг",
        "price": 450,
        "buy_price": 230,
        "badge": "",
        "image": "podonki_podgon",
        "variants": [
            ("Лимонад", 1),
        ],
    },
    {
        "category": "liquids",
        "name": "Puffmi 50 мг",
        "price": 400,
        "buy_price": 160,
        "badge": "",
        "image": "puffmi_liq",
        "variants": [
            ("Груша-лимонад", 1),
        ],
    },
    {
        "category": "liquids",
        "name": "Delta 60 мг",
        "price": 400,
        "buy_price": 180,
        "badge": "",
        "image": "delta_liq",
        "variants": [
            ("Шоколадная (Киллер Бров)", 1),
        ],
    },
    # ---------- ОДНОРАЗКИ (9 шт.) ----------
    {
        "category": "disposables",
        "name": "Pillow Talk 40 000",
        "price": 950,
        "buy_price": 450,
        "badge": "✨ Новинка",
        "image": "PIllowTANK40k",
        "variants": [
            ("Микс (уточнить вкус)", 2),
        ],
    },
    {
        "category": "disposables",
        "name": "Funky Lands D 15 000",
        "price": 800,
        "buy_price": 350,
        "badge": "🔥 Хит",
        "image": "FUnki_lands",
        "variants": [
            ("Двойное яблоко-лёд", 3),
        ],
    },
    {
        "category": "disposables",
        "name": "Geek Bar 32 000",
        "price": 800,
        "buy_price": 300,
        "badge": "🔥 Хит",
        "image": "Geek Bar 32000",
        "variants": [
            ("Прохладная мята", 1),
        ],
    },
    {
        "category": "disposables",
        "name": "YOOZ 15 000",
        "price": 800,
        "buy_price": 290,
        "badge": "",
        "image": "YOOZ15000 (1)",
        "variants": [
            ("Мята", 1),
        ],
    },
    {
        "category": "disposables",
        "name": "YOOZ 25 000",
        "price": 850,
        "buy_price": 360,
        "badge": "🔥 Хит",
        "image": "YOOZ25000",
        "variants": [
            ("Персик-лёд", 1),
            ("Яблочный лимонад", 1),
        ],
    },
    # ---------- СНЮС (7 шт.) ----------
    {
        "category": "snus",
        "name": "Isterika 205 мг",
        "price": 400,
        "buy_price": 200,
        "badge": "🔥 Хит",
        "image": "isterika_snus",
        "variants": [
            ("Ледяная мята", 1),
            ("Кислый Skittles", 1),
            ("Малина-смородина", 1),
            ("Виноград-энергетик", 1),
        ],
    },
    {
        "category": "snus",
        "name": "Снюс Delta",
        "price": 400,
        "buy_price": 180,
        "badge": "✨ Новинка",
        "image": "snus_delta",
        "variants": [
            ("Адреналин Hot Effect", 2),
            ("Адреналин Раш Экстра", 1),
        ],
    },
]

# Запасные имена для поиска картинок
IMAGE_ALIASES = {
    "catskill": ["catskill", "catswill", "CATSWILLEXTAHARD"],
    "XROS5mini1": ["XROS5mini1", "XROS5mini2", "xros5mini", "XROS5miniLim"],
    "Geek Bar 32000": ["Geek Bar 32000", "geek_bar_32000"],
    "YOOZ15000 (1)": ["YOOZ15000 (1)", "YOOZ15000"],
    "YOOZ25000": ["YOOZ25000", "YOOZ25000 (1)"],
    "FUnki_lands": ["FUnki_lands", "FUnki_land1s"],
    "isterika_snus": ["isterika_snus", "snus_delta"],
}


# ================= БАЗА ДАННЫХ =================
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            name TEXT NOT NULL,
            price INTEGER NOT NULL,
            buy_price INTEGER NOT NULL DEFAULT 0,
            badge TEXT DEFAULT '',
            image TEXT NOT NULL,
            views_count INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS variants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT DEFAULT '',
            first_name TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            last_seen TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER DEFAULT 0,
            visit_date TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS product_views (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            user_id INTEGER DEFAULT 0,
            view_date TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER DEFAULT 0,
            username TEXT DEFAULT '',
            customer_name TEXT DEFAULT '',
            items_json TEXT NOT NULL,
            total_price INTEGER NOT NULL,
            total_profit INTEGER NOT NULL DEFAULT 0,
            pickup_point TEXT NOT NULL,
            comment TEXT DEFAULT '',
            status TEXT DEFAULT 'new',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER DEFAULT 0,
            user_id INTEGER DEFAULT 0,
            author_name TEXT NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            variant_name TEXT DEFAULT '',
            rating INTEGER NOT NULL,
            text TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )

    cur.execute("SELECT COUNT(*) FROM products")
    if cur.fetchone()[0] == 0:
        for item in INITIAL_CATALOG:
            cur.execute(
                """
                INSERT INTO products (category, name, price, buy_price, badge, image)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    item["category"],
                    item["name"],
                    item["price"],
                    item["buy_price"],
                    item["badge"],
                    item["image"],
                ),
            )
            prod_id = cur.lastrowid
            for v_name, v_stock in item["variants"]:
                cur.execute(
                    "INSERT INTO variants (product_id, name, stock) VALUES (?, ?, ?)",
                    (prod_id, v_name, v_stock),
                )
        conn.commit()
        logger.info("Каталог инициализирован (%d позиций).", len(INITIAL_CATALOG))

    conn.close()


def upsert_user(user_id: int, username: str = "", first_name: str = ""):
    if not user_id:
        return
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
    if cur.fetchone():
        cur.execute(
            "UPDATE users SET username = ?, first_name = ?, last_seen = ? WHERE user_id = ?",
            (username or "", first_name or "", now, user_id),
        )
    else:
        cur.execute(
            "INSERT INTO users (user_id, username, first_name, created_at, last_seen) VALUES (?, ?, ?, ?, ?)",
            (user_id, username or "", first_name or "", now, now),
        )
    conn.commit()
    conn.close()


# ================= БОТ (AIOGRAM) =================
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)


class BroadcastState(StatesGroup):
    waiting_content = State()
    confirming = State()


def shop_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛍 Открыть KOSMOS SHOP", web_app=WebAppInfo(url=WEBAPP_URL))]
        ]
    )


@router.message(Command("start"))
async def cmd_start(message: Message):
    u = message.from_user
    upsert_user(u.id, u.username or "", u.first_name or "")
    text = (
        f"👋 Привет, <b>{u.first_name or 'друг'}</b>!\n\n"
        "Добро пожаловать в <b>KOSMOS SHOP</b> — Челябинск.\n"
        "Нажми на кнопку ниже, чтобы открыть каталог, карту точек встречи и отзывы."
    )
    if u.id == ADMIN_ID:
        text += (
            "\n\n🛡 <b>Команды администратора:</b>\n"
            "/stats — статистика визитов, юзеров и просмотров\n"
            "/post — сделать рассылку всем пользователям\n"
            "/stock — список ID товаров и остатков\n"
            "/setprice &lt;id&gt; &lt;цена&gt; — изменить цену\n"
            "/setstock &lt;variant_id&gt; &lt;кол-во&gt; — изменить остаток"
        )
    await message.answer(text, reply_markup=shop_keyboard())


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db()
    cur = conn.cursor()

    total_users = cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    new_today = cur.execute(
        "SELECT COUNT(*) FROM users WHERE created_at LIKE ?", (f"{today}%",)
    ).fetchone()[0]
    visits_today = cur.execute(
        "SELECT COUNT(*) FROM visits WHERE visit_date = ?", (today,)
    ).fetchone()[0]
    unique_today = cur.execute(
        "SELECT COUNT(DISTINCT user_id) FROM visits WHERE visit_date = ? AND user_id > 0",
        (today,),
    ).fetchone()[0]

    orders_today = cur.execute(
        "SELECT COUNT(*), COALESCE(SUM(total_price), 0), COALESCE(SUM(total_profit), 0) "
        "FROM orders WHERE created_at LIKE ?",
        (f"{today}%",),
    ).fetchone()
    orders_all = cur.execute(
        "SELECT COUNT(*), COALESCE(SUM(total_price), 0), COALESCE(SUM(total_profit), 0) FROM orders"
    ).fetchone()

    top_today = cur.execute(
        """
        SELECT p.name, COUNT(pv.id) as cnt
        FROM product_views pv
        JOIN products p ON p.id = pv.product_id
        WHERE pv.view_date = ?
        GROUP BY pv.product_id
        ORDER BY cnt DESC LIMIT 5
        """,
        (today,),
    ).fetchall()

    top_all = cur.execute(
        "SELECT name, views_count FROM products WHERE views_count > 0 ORDER BY views_count DESC LIMIT 5"
    ).fetchall()

    reviews_cnt = cur.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
    conn.close()

    top_today_str = (
        "\n".join([f"  {i+1}. {r['name']} — <b>{r['cnt']}</b>" for i, r in enumerate(top_today)])
        if top_today
        else "  пока нет просмотров"
    )
    top_all_str = (
        "\n".join([f"  {i+1}. {r['name']} — <b>{r['views_count']}</b>" for i, r in enumerate(top_all)])
        if top_all
        else "  пока нет просмотров"
    )

    msg = (
        f"📊 <b>Статистика KOSMOS SHOP ({today})</b>\n\n"
        f"👥 <b>Пользователи:</b> {total_users} (новых сегодня: +{new_today})\n"
        f"👀 <b>Визитов сегодня:</b> {visits_today} (уникальных: {unique_today})\n"
        f"⭐ <b>Отзывов в базе:</b> {reviews_cnt}\n\n"
        f"💰 <b>Заказы сегодня:</b> {orders_today[0]} шт. | Выручка: {orders_today[1]} ₽ | Маржа: +{orders_today[2]} ₽\n"
        f"🏦 <b>За всё время:</b> {orders_all[0]} шт. | Выручка: {orders_all[1]} ₽ | Маржа: +{orders_all[2]} ₽\n\n"
        f"🔥 <b>Топ просмотров сегодня:</b>\n{top_today_str}\n\n"
        f"🏆 <b>Топ просмотров за всё время:</b>\n{top_all_str}"
    )
    await message.answer(msg)


@router.message(Command("stock"))
async def cmd_stock(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    conn = get_db()
    products = conn.execute("SELECT * FROM products ORDER BY category, id").fetchall()
    lines = ["📦 <b>Склад (ID товара | ID вкуса):</b>\n"]
    for p in products:
        variants = conn.execute(
            "SELECT id, name, stock FROM variants WHERE product_id = ?", (p["id"],)
        ).fetchall()
        total = sum(v["stock"] for v in variants)
        lines.append(f"<b>#{p['id']} {p['name']}</b> — {p['price']} ₽ (всего: {total} шт.)")
        for v in variants:
            if v["stock"] > 0:
                lines.append(f"   • [v:{v['id']}] {v['name']}: {v['stock']} шт.")
    conn.close()

    chunk = ""
    for line in lines:
        if len(chunk) + len(line) + 1 > 3800:
            await message.answer(chunk)
            chunk = line + "\n"
        else:
            chunk += line + "\n"
    if chunk:
        await message.answer(chunk)


@router.message(Command("setprice"))
async def cmd_setprice(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        await message.answer("Использование: <code>/setprice &lt;id_товара&gt; &lt;цена&gt;</code>")
        return
    pid, price = int(parts[1]), int(parts[2])
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE products SET price = ? WHERE id = ?", (price, pid))
    updated = cur.rowcount
    conn.commit()
    conn.close()
    if updated:
        await message.answer(f"✅ Цена товара #{pid} обновлена на <b>{price} ₽</b>.")
    else:
        await message.answer("❌ Товар с таким ID не найден.")


@router.message(Command("setstock"))
async def cmd_setstock(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        await message.answer("Использование: <code>/setstock &lt;id_вкуса&gt; &lt;количество&gt;</code> (ID вкуса смотри в /stock)")
        return
    vid, qty = int(parts[1]), int(parts[2])
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE variants SET stock = ? WHERE id = ?", (qty, vid))
    updated = cur.rowcount
    conn.commit()
    conn.close()
    if updated:
        await message.answer(f"✅ Остаток варианта [v:{vid}] изменён на <b>{qty} шт.</b>")
    else:
        await message.answer("❌ Вариант с таким ID не найден. Посмотри [v:ID] через /stock.")


# ---------- РАССЫЛКА (/post) ----------
@router.message(Command("post"))
async def cmd_post(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.set_state(BroadcastState.waiting_content)
    await message.answer(
        "📢 <b>Режим рассылки</b>\n\n"
        "Пришли сообщение для отправки всем пользователям (текст, фото с подписью или видео).\n"
        "Для отмены отправь /cancel."
    )


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.clear()
    await message.answer("❌ Действие отменено.")


@router.message(BroadcastState.waiting_content)
async def broadcast_preview(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.update_data(chat_id=message.chat.id, message_id=message.message_id)
    conn = get_db()
    cnt = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=f"✅ Отправить ({cnt} чел.)", callback_data="bc_send"),
                InlineKeyboardButton(text="❌ Отмена", callback_data="bc_cancel"),
            ]
        ]
    )
    await state.set_state(BroadcastState.confirming)
    await message.answer("Подтверди отправку этого поста всем пользователям (к посту добавится кнопка магазина):", reply_markup=kb)


@router.callback_query(F.data == "bc_cancel")
async def cb_bc_cancel(call: CallbackQuery, state: FSMContext):
    if call.from_user.id != ADMIN_ID:
        return
    await state.clear()
    await call.message.edit_text("❌ Рассылка отменена.")


@router.callback_query(F.data == "bc_send")
async def cb_bc_send(call: CallbackQuery, state: FSMContext):
    if call.from_user.id != ADMIN_ID:
        return
    data = await state.get_data()
    await state.clear()
    src_chat = data.get("chat_id")
    src_msg = data.get("message_id")
    if not src_chat or not src_msg:
        await call.message.edit_text("❌ Нет данных для рассылки.")
        return

    conn = get_db()
    user_ids = [r[0] for r in conn.execute("SELECT user_id FROM users").fetchall()]
    conn.close()

    await call.message.edit_text(f"🚀 Запускаю рассылку на {len(user_ids)} пользователей...")
    sent = 0
    failed = 0
    kb = shop_keyboard()
    for uid in user_ids:
        try:
            await bot.copy_message(chat_id=uid, from_chat_id=src_chat, message_id=src_msg, reply_markup=kb)
            sent += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)

    await call.message.answer(f"✅ <b>Рассылка завершена!</b>\nДоставлено: <b>{sent}</b>\nЗаблокировали бота: <b>{failed}</b>")


# ---------- МОДЕРАЦИЯ ЗАКАЗОВ И ОТЗЫВОВ ----------
@router.callback_query(F.data.startswith("order_done:"))
async def cb_order_done(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        return
    order_id = int(call.data.split(":")[1])
    conn = get_db()
    conn.execute("UPDATE orders SET status = 'completed' WHERE id = ?", (order_id,))
    conn.commit()
    conn.close()
    await call.answer("Заказ отмечен как выдан ✅")
    try:
        await call.message.edit_reply_markup(reply_markup=None)
        await call.message.reply(f"✅ Заказ #{order_id} выдан.")
    except Exception:
        pass


@router.callback_query(F.data.startswith("del_review:"))
async def cb_del_review(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        return
    rev_id = int(call.data.split(":")[1])
    conn = get_db()
    conn.execute("DELETE FROM reviews WHERE id = ?", (rev_id,))
    conn.commit()
    conn.close()
    await call.answer("Отзыв удалён 🗑")
    try:
        await call.message.edit_text(f"🗑 Отзыв #{rev_id} удалён администратором.")
    except Exception:
        pass


# ================= ВЕБ-СЕРВЕР (AIOHTTP) =================
def find_image_file(requested_name: str):
    clean = unquote(requested_name).strip()
    candidates = IMAGE_ALIASES.get(clean, [clean])
    search_dirs = [IMAGES_DIR, BASE_DIR]
    exts = ["", ".jpg", ".jpeg", ".png", ".webp", ".JPG", ".PNG", ".WEBP"]

    for directory in search_dirs:
        if not directory.exists():
            continue
        files_map = {f.name.lower(): f for f in directory.iterdir() if f.is_file()}
        stems_map = {f.stem.lower(): f for f in directory.iterdir() if f.is_file()}
        for cand in candidates:
            low = cand.lower()
            if low in files_map:
                return files_map[low]
            if low in stems_map:
                return stems_map[low]
            for ext in exts:
                if (low + ext.lower()) in files_map:
                    return files_map[low + ext.lower()]
    return None


def svg_placeholder(title: str) -> str:
    safe = (title or "KOSMOS").replace("&", "").replace("<", "").replace(">", "")[:22]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#191628"/>
      <stop offset="100%" stop-color="#111118"/>
    </linearGradient>
  </defs>
  <rect width="400" height="400" fill="url(#g)"/>
  <circle cx="200" cy="175" r="58" fill="#8b5cf6" fill-opacity="0.16" stroke="#8b5cf6" stroke-opacity="0.5" stroke-width="2"/>
  <text x="200" y="187" text-anchor="middle" fill="#c4b5fd" font-family="sans-serif" font-size="38" font-weight="700">K</text>
  <text x="200" y="278" text-anchor="middle" fill="#a1a1aa" font-family="sans-serif" font-size="18" font-weight="600">{safe}</text>
  <text x="200" y="305" text-anchor="middle" fill="#52525b" font-family="sans-serif" font-size="13">KOSMOS SHOP</text>
</svg>"""


async def handle_static_file(request: web.Request):
    filename = request.match_info.get("filename", "index.html")
    if filename == "":
        filename = "index.html"
    allowed = {"index.html", "style.css", "app.js"}
    if filename not in allowed:
        return web.Response(status=404, text="Not found")
    path = BASE_DIR / filename
    if not path.exists():
        return web.Response(status=404, text="File missing")
    return web.FileResponse(path, headers={"Cache-Control": "no-store, no-cache, must-revalidate"})


async def handle_image(request: web.Request):
    name = request.match_info["name"]
    found = find_image_file(name)
    if found:
        return web.FileResponse(found, headers={"Cache-Control": "public, max-age=86400"})
    return web.Response(text=svg_placeholder(name), content_type="image/svg+xml")


async def api_products(request: web.Request):
    conn = get_db()
    products = conn.execute("SELECT * FROM products ORDER BY id ASC").fetchall()
    result = []
    for p in products:
        variants = conn.execute(
            "SELECT id, name, stock FROM variants WHERE product_id = ? ORDER BY id ASC",
            (p["id"],),
        ).fetchall()
        rev_stat = conn.execute(
            "SELECT COUNT(*) as cnt, COALESCE(AVG(rating), 0) as avg_r FROM reviews WHERE product_id = ?",
            (p["id"],),
        ).fetchone()
        total_stock = sum(v["stock"] for v in variants)
        result.append(
            {
                "id": p["id"],
                "category": p["category"],
                "name": p["name"],
                "price": p["price"],
                "badge": p["badge"],
                "image": p["image"],
                "views": p["views_count"],
                "total_stock": total_stock,
                "rating_avg": round(rev_stat["avg_r"], 1) if rev_stat["cnt"] else 0,
                "reviews_count": rev_stat["cnt"],
                "variants": [{"id": v["id"], "name": v["name"], "stock": v["stock"]} for v in variants],
            }
        )
    conn.close()
    return web.json_response({"products": result, "manager": MANAGER_USERNAME})


async def api_track_visit(request: web.Request):
    try:
        data = await request.json()
    except Exception:
        data = {}
    uid = int(data.get("user_id") or 0)
    username = str(data.get("username") or "")
    first_name = str(data.get("first_name") or "")
    if uid:
        upsert_user(uid, username, first_name)
    now = datetime.now()
    conn = get_db()
    conn.execute(
        "INSERT INTO visits (user_id, visit_date, created_at) VALUES (?, ?, ?)",
        (uid, now.strftime("%Y-%m-%d"), now.strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()
    return web.json_response({"ok": True})


async def api_track_view(request: web.Request):
    try:
        data = await request.json()
    except Exception:
        return web.json_response({"ok": False}, status=400)
    pid = int(data.get("product_id") or 0)
    uid = int(data.get("user_id") or 0)
    if pid > 0:
        today = datetime.now().strftime("%Y-%m-%d")
        conn = get_db()
        conn.execute("UPDATE products SET views_count = views_count + 1 WHERE id = ?", (pid,))
        conn.execute(
            "INSERT INTO product_views (product_id, user_id, view_date) VALUES (?, ?, ?)",
            (pid, uid, today),
        )
        conn.commit()
        conn.close()
    return web.json_response({"ok": True})


async def api_create_order(request: web.Request):
    try:
        data = await request.json()
    except Exception:
        return web.json_response({"ok": False, "error": "Некорректные данные"}, status=400)

    items = data.get("items") or []
    pickup_point = str(data.get("pickup_point") or "Не указана").strip()
    comment = str(data.get("comment") or "").strip()
    uid = int(data.get("user_id") or 0)
    username = str(data.get("username") or "").strip()
    customer_name = str(data.get("customer_name") or "Покупатель").strip()

    if not items:
        return web.json_response({"ok": False, "error": "Корзина пуста"}, status=400)

    if uid:
        upsert_user(uid, username, customer_name)

    conn = get_db()
    cur = conn.cursor()

    validated_items = []
    total_price = 0
    total_profit = 0

    for it in items:
        vid = int(it.get("variant_id") or 0)
        qty = max(1, int(it.get("qty") or 1))
        row = cur.execute(
            """
            SELECT v.id as vid, v.name as vname, v.stock, p.id as pid, p.name as pname, p.price, p.buy_price
            FROM variants v
            JOIN products p ON p.id = v.product_id
            WHERE v.id = ?
            """,
            (vid,),
        ).fetchone()
        if not row:
            conn.close()
            return web.json_response({"ok": False, "error": "Товар не найден"}, status=400)
        if row["stock"] < qty:
            conn.close()
            return web.json_response(
                {"ok": False, "error": f"Недостаточно в наличии: {row['pname']} ({row['vname']})"},
                status=400,
            )
        cur.execute("UPDATE variants SET stock = stock - ? WHERE id = ?", (qty, vid))
        line_sum = row["price"] * qty
        line_profit = (row["price"] - row["buy_price"]) * qty
        total_price += line_sum
        total_profit += line_profit
        validated_items.append(
            {
                "product_id": row["pid"],
                "variant_id": row["vid"],
                "product_name": row["pname"],
                "variant_name": row["vname"],
                "price": row["price"],
                "qty": qty,
            }
        )

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute(
        """
        INSERT INTO orders (user_id, username, customer_name, items_json, total_price, total_profit, pickup_point, comment, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'new', ?)
        """,
        (
            uid,
            username,
            customer_name,
            json.dumps(validated_items, ensure_ascii=False),
            total_price,
            total_profit,
            pickup_point,
            comment,
            now_str,
        ),
    )
    order_id = cur.lastrowid
    conn.commit()
    conn.close()

    items_text = "\n".join(
        [
            f"• <b>{i['product_name']}</b> ({i['variant_name']}) × {i['qty']} = {i['price'] * i['qty']} ₽"
            for i in validated_items
        ]
    )
    user_link = f"@{username}" if username else f"<a href='tg://user?id={uid}'>{customer_name}</a>"
    admin_msg = (
        f"🛒 <b>НОВЫЙ ЗАКАЗ #{order_id}</b>\n\n"
        f"👤 <b>Клиент:</b> {customer_name} ({user_link})\n"
        f"📍 <b>Точка / доставка:</b> {pickup_point}\n"
        + (f"💬 <b>Комментарий:</b> {comment}\n" if comment else "")
        + f"\n📦 <b>Состав:</b>\n{items_text}\n\n"
        f"💵 <b>Итого:</b> {total_price} ₽\n"
        f"📈 <b>Чистая маржа:</b> +{total_profit} ₽"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="✅ Отметить как выдан", callback_data=f"order_done:{order_id}")]]
    )
    try:
        await bot.send_message(ADMIN_ID, admin_msg, reply_markup=kb)
    except Exception as e:
        logger.error("Ошибка уведомления админу: %s", e)

    if uid:
        try:
            await bot.send_message(
                uid,
                f"✅ <b>Заказ #{order_id} принят!</b>\n"
                f"📍 Точка: {pickup_point}\n"
                f"💵 Сумма: {total_price} ₽\n\n"
                "Скоро свяжемся с тобой для согласования времени встречи.",
            )
        except Exception:
            pass

    return web.json_response({"ok": True, "order_id": order_id, "total_price": total_price})


async def api_get_orders(request: web.Request):
    uid = int(request.query.get("user_id") or 0)
    if not uid:
        return web.json_response({"orders": []})
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC LIMIT 30", (uid,)
    ).fetchall()
    conn.close()
    orders = []
    for r in rows:
        orders.append(
            {
                "id": r["id"],
                "items": json.loads(r["items_json"]),
                "total_price": r["total_price"],
                "pickup_point": r["pickup_point"],
                "status": r["status"],
                "created_at": r["created_at"],
            }
        )
    return web.json_response({"orders": orders})


async def api_get_reviews(request: web.Request):
    pid = request.query.get("product_id")
    conn = get_db()
    if pid and pid.isdigit():
        rows = conn.execute(
            "SELECT * FROM reviews WHERE product_id = ? ORDER BY id DESC LIMIT 50", (int(pid),)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM reviews ORDER BY id DESC LIMIT 80").fetchall()
    stat = conn.execute("SELECT COUNT(*) as cnt, COALESCE(AVG(rating), 0) as avg_r FROM reviews").fetchone()
    conn.close()

    return web.json_response(
        {
            "avg_rating": round(stat["avg_r"], 1) if stat["cnt"] else 0,
            "total_count": stat["cnt"],
            "reviews": [
                {
                    "id": r["id"],
                    "author_name": r["author_name"],
                    "product_id": r["product_id"],
                    "product_name": r["product_name"],
                    "variant_name": r["variant_name"],
                    "rating": r["rating"],
                    "text": r["text"],
                    "created_at": r["created_at"],
                }
                for r in rows
            ],
        }
    )


async def api_create_review(request: web.Request):
    try:
        data = await request.json()
    except Exception:
        return web.json_response({"ok": False, "error": "Некорректные данные"}, status=400)

    order_id = int(data.get("order_id") or 0)
    uid = int(data.get("user_id") or 0)
    author_name = str(data.get("author_name") or "Покупатель").strip()[:40]
    product_id = int(data.get("product_id") or 0)
    product_name = str(data.get("product_name") or "").strip()
    variant_name = str(data.get("variant_name") or "").strip()
    rating = max(1, min(5, int(data.get("rating") or 5)))
    text = str(data.get("text") or "").strip()[:600]

    if not product_id or not text:
        return web.json_response({"ok": False, "error": "Напишите текст отзыва"}, status=400)

    now_str = datetime.now().strftime("%d.%m.%Y")
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO reviews (order_id, user_id, author_name, product_id, product_name, variant_name, rating, text, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (order_id, uid, author_name, product_id, product_name, variant_name, rating, text, now_str),
    )
    rev_id = cur.lastrowid
    conn.commit()
    conn.close()

    stars = "⭐" * rating
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🗑 Удалить отзыв", callback_data=f"del_review:{rev_id}")]]
    )
    try:
        await bot.send_message(
            ADMIN_ID,
            f"⭐ <b>Новый отзыв #{rev_id}</b>\n"
            f"👤 {author_name}\n"
            f"📦 {product_name}" + (f" • {variant_name}" if variant_name else "") + "\n"
            f"{stars} ({rating}/5)\n\n"
            f"💬 {text}",
            reply_markup=kb,
        )
    except Exception:
        pass

    return web.json_response({"ok": True, "review_id": rev_id})


async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle_static_file)
    app.router.add_get("/{filename:(index\\.html|style\\.css|app\\.js)}", handle_static_file)
    app.router.add_get("/images/{name:.+}", handle_image)

    app.router.add_get("/api/products", api_products)
    app.router.add_post("/api/track/visit", api_track_visit)
    app.router.add_post("/api/track/view", api_track_view)
    app.router.add_post("/api/orders", api_create_order)
    app.router.add_get("/api/orders", api_get_orders)
    app.router.add_get("/api/reviews", api_get_reviews)
    app.router.add_post("/api/reviews", api_create_review)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    logger.info("Веб-сервер запущен на порту %d", PORT)
    return runner


async def main():
    init_db()
    runner = await start_web_server()
    try:
        await dp.start_polling(bot)
    finally:
        await runner.cleanup()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())