import asyncio
import csv
import io
import json
import logging
import sqlite3
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from logging.handlers import RotatingFileHandler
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
    BufferedInputFile,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    WebAppInfo,
)

# === [ANCHOR: 01_CONFIG] ===
BOT_TOKEN = "9281747041:AAFUIbPxeJiTPmJdUk0h8lGYU45-H_1-cPU"
ADMIN_ID = 1122247879
WEBAPP_URL = "https://89-125-129-166.sslip.io"
MANAGER_USERNAME = "KOSMOS1_SH0P1_BOT"  # Поменяй на личный username без @
PORT = 8080

CHELYABINSK_TZ = timezone(timedelta(hours=5))
DAILY_REPORT_HOUR = 22  # Вечерняя сводка и автобэкап в 22:00 по Челябинску
BACKUP_KEEP_DAYS = 14

# Система лояльности (бонусы)
BONUS_CASHBACK_PERCENT = 5      # 5% кэшбэк бонусами после выдачи заказа
BONUS_MAX_PAY_PERCENT = 30      # Оплата бонусами до 30% от суммы заказа

# Защита API от спама (запросов в минуту с одного IP)
RATE_LIMIT_WINDOW_SEC = 60
RATE_LIMIT_MAX_API = 90
RATE_LIMIT_MAX_WRITE = 15

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "shop.db"
IMAGES_DIR = BASE_DIR / "images"
BACKUPS_DIR = BASE_DIR / "backups"
LOG_PATH = BASE_DIR / "shop.log"

# Логирование одновременно в консоль и файл shop.log (ротация по 5 МБ, 3 копии)
log_formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
file_handler = RotatingFileHandler(LOG_PATH, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8")
file_handler.setFormatter(log_formatter)
stream_handler = logging.StreamHandler()
stream_handler.setFormatter(log_formatter)

logging.basicConfig(level=logging.INFO, handlers=[file_handler, stream_handler])
logger = logging.getLogger("kosmos_shop")


# === [ANCHOR: 02_CATEGORIES] ===
CATEGORY_META = [
    {"key": "liquids", "title": "Жидкости", "cover": "cat_liquids"},
    {"key": "disposables", "title": "Одноразки", "cover": "cat_disposables"},
    {"key": "consumables", "title": "Расходники", "cover": "cat_consumables"},
    {"key": "pods", "title": "Под-системы", "cover": "cat_pods"},
    {"key": "snus", "title": "Снюс", "cover": "cat_snus"},
]

PROMO_BANNERS = [
    {"key": "promo_price", "title": "Гарантия лучшей цены", "cover": "promo_price"},
    {"key": "promo_delivery", "title": "Доставка по Челябинску", "cover": "promo_delivery"},
]


# === [ANCHOR: 03_CATALOG] ===
INITIAL_CATALOG = [
    # ---------- ПОДЫ ----------
    {
        "category": "pods",
        "brand": "Smoant",
        "name": "Smoant Pasito II",
        "price": 2300,
        "buy_price": 1690,
        "badge": "🔥 Хит",
        "strength": "До 80W • 2500 mAh",
        "specs": "Аккумулятор: 2500 мАч • Мощность: до 80 Вт • Бак: 6 мл • Быстрая зарядка Type-C",
        "video_url": "",
        "images": ["PASITO2", "PASITO21"],
        "variants": [("Изумрудный", 1)],
    },
    {
        "category": "pods",
        "brand": "Vaporesso",
        "name": "Vaporesso XROS 6",
        "price": 2000,
        "buy_price": 1450,
        "badge": "✨ Новинка",
        "strength": "1500 mAh • TFT",
        "specs": "Аккумулятор: 1500 мАч • Цветной TFT-экран • Совместим со всеми картриджами XROS",
        "video_url": "",
        "images": ["XROS6", "XROS61"],
        "variants": [("Серый", 1), ("Коричневый", 1), ("Нежно-манговый / персиковый", 1)],
    },
    {
        "category": "pods",
        "brand": "Vaporesso",
        "name": "Vaporesso XROS 5",
        "price": 1900,
        "buy_price": 1380,
        "badge": "🔥 Хит",
        "strength": "1500 mAh • COREX 3.0",
        "specs": "Аккумулятор: 1500 мАч • Быстрая зарядка 2A • Технология COREX 3.0 • Регулировка обдува",
        "video_url": "",
        "images": ["XROS5", "XROS51"],
        "variants": [("Фиолетовый", 1), ("Нежно-розовый", 1), ("Мятный", 1), ("Красный", 1)],
    },
    {
        "category": "pods",
        "brand": "Vaporesso",
        "name": "Vaporesso XROS 6 Mini",
        "price": 1500,
        "buy_price": 990,
        "badge": "✨ Новинка",
        "strength": "1500 mAh • Компакт",
        "specs": "Аккумулятор: 1500 мАч • Плавная регулировка обдува • Компактный корпус • Type-C",
        "video_url": "",
        "images": ["XROS6mini", "XROS6mini1"],
        "variants": [("Светло-голубой / серый", 1), ("Оранжевый", 2), ("Зелёный мятный", 1)],
    },
    {
        "category": "pods",
        "brand": "Vaporesso",
        "name": "Vaporesso XROS 5 Mini",
        "price": 1300,
        "buy_price": 920,
        "badge": "🔥 Хит",
        "strength": "1500 mAh • COREX 3.0",
        "specs": "Аккумулятор: 1500 мАч • Автозатяжка • Регулировка обдува • Картридж COREX 3.0",
        "video_url": "",
        "images": ["XROS5mini1", "XROS5mini2"],
        "variants": [("Зелёный", 1), ("Синий", 2), ("Голубой", 2), ("Фиолетовый", 2), ("Нежно-голубой", 2)],
    },

    # ---------- ЖИДКОСТИ ----------
    {
        "category": "liquids",
        "brand": "Annima Love",
        "name": "Annima Love 80 мг",
        "price": 400,
        "buy_price": 245,
        "badge": "🔥 Хит",
        "strength": "80 мг",
        "specs": "Крепость: 80 мг (Killer / Hard) • Объём: 30 мл • Баланс PG/VG: 50/50",
        "video_url": "",
        "images": ["ANIMMA80mg", "ANIMMA80mg1"],
        "variants": [
            ("Малина", 1), ("Апельсин", 1), ("Клубника", 1), ("Банан", 1),
            ("Фруктовый энергетик", 1), ("Фруктовый тик-так", 1), ("Апельсин-вишня", 1), ("Яблоки", 1),
            ("Яблочный лимонад", 1), ("Ягодная жвачка", 1), ("Арбузный смузи", 1), ("Red Bull с ананасом", 1),
            ("Розовый лимонад", 1), ("Чернично-малиновые червячки", 1), ("Клубничный коктейль", 1), ("Груша-малина-газировка", 1),
        ],
    },
    {
        "category": "liquids",
        "brand": "Злая Лабуба",
        "name": "Злая Лабуба 70 мг",
        "price": 400,
        "buy_price": 210,
        "badge": "🔥 Хит",
        "strength": "70 мг",
        "specs": "Крепость: 70 мг (Extra Hard) • Объём: 30 мл • Яркие ягодные и конфетные миксы",
        "video_url": "",
        "images": ["labuba", "labuba1"],
        "variants": [
            ("Лесные ягоды", 2), ("Киви-малина", 2), ("Клубника-киви", 1), ("Мятная жвачка", 1),
            ("Виноград-клубника", 1), ("Клубника-персик", 1), ("Виноград-малина", 1), ("Земляничные червячки", 1),
            ("Арбуз-земляника", 1), ("Арбуз-малина", 1), ("Клубничная жвачка", 1), ("Фруктовые леденцы", 1), ("Холодный виноград", 1),
        ],
    },
    {
        "category": "liquids",
        "brand": "Злая Монашка",
        "name": "Злая Монашка 80 мг Heart",
        "price": 400,
        "buy_price": 260,
        "badge": "🔥 Хит",
        "strength": "80 мг",
        "specs": "Крепость: 80 мг (Extra Hard) • Объём: 30 мл • Насыщенная арома и выраженный холодок",
        "video_url": "",
        "images": ["monashka", "monashka1"],
        "variants": [
            ("Ягодная жвачка", 1), ("Жвачка с киви и малиной", 1), ("Цитрусовый бум", 1), ("Земляника-черника", 1),
            ("Хуба Буба с кислым яблоком", 1), ("Арбуз-жвачка-дыня", 1), ("Жвачка с кислой малиной", 1), ("Вишнёвый тик-так", 1),
            ("Кислая мармеладная лента", 1), ("Виноградный Skittles", 1), ("Смородиновый холодок", 1), ("Чупа-чупс с колой", 1),
            ("Ежевика-виноград Mentos", 1), ("Кислый земляничный Чупа-чупс", 1), ("Арбузная конфета", 1),
        ],
    },
    {
        "category": "liquids",
        "brand": "Skala",
        "name": "Скала 50 мг",
        "price": 400,
        "buy_price": 210,
        "badge": "🔥 Хит",
        "strength": "50 мг",
        "specs": "Крепость: 50 мг (5% Original) • Объём: 30 мл • Фирменный ледяной эффект",
        "video_url": "",
        "images": ["SKALA50MG", "SKALA50MG1"],
        "variants": [
            ("Лимонад со льдом", 2), ("Эрл Грей со льдом", 2), ("Тархун со льдом", 1), ("Кактус со льдом", 1),
            ("Дыня со льдом", 1), ("Манго со льдом", 1), ("Яблоко со льдом", 1), ("Ментол со льдом", 1),
        ],
    },
    {
        "category": "liquids",
        "brand": "DUALL",
        "name": "DUALL 50 мг",
        "price": 400,
        "buy_price": 190,
        "badge": "",
        "strength": "50 мг",
        "specs": "Крепость: 50 мг (Hard) • Объём: 30 мл • Классическая сбалансированная линейка",
        "video_url": "",
        "images": ["duall", "duall1"],
        "variants": [("Манго-Апельсин", 4)],
    },
    {
        "category": "liquids",
        "brand": "Podonki",
        "name": "Подонки Подгон 50 мг",
        "price": 400,
        "buy_price": 165,
        "badge": "🔥 Хит",
        "strength": "50 мг",
        "specs": "Крепость: 50 мг • Объём: 30 мл • Мягкий пар на каждый день",
        "video_url": "",
        "images": ["podonki_podgon", "podonki_podgon1"],
        "variants": [("Ментол-мята", 3)],
    },
    {
        "category": "liquids",
        "brand": "Podonki",
        "name": "Подонки & Isterika 70 мг",
        "price": 450,
        "buy_price": 210,
        "badge": "✨ Новинка",
        "strength": "70 мг",
        "specs": "Крепость: 70 мг • Объём: 30 мл • Коллаборация Podonki & Isterika",
        "video_url": "",
        "images": ["podonki_hysteria", "podonki_hysteria1"],
        "variants": [("Вотермелон", 1), ("Оушен Кенди", 1), ("Ласт Хаб Кола-Сода-Лёд", 1)],
    },
    {
        "category": "liquids",
        "brand": "Catswill",
        "name": "Catswill Extra 50 мг",
        "price": 400,
        "buy_price": 250,
        "badge": "✨ Новинка",
        "strength": "50 мг",
        "specs": "Крепость: 50 мг (Extra Hard) • Объём: 30 мл • Яркая фруктовая кислинка",
        "video_url": "",
        "images": ["CATSWILLEXTAHARD", "CATSWILLEXTAHARD1"],
        "variants": [("Манго-персик-апельсин", 1), ("Лимон-персик-лёд", 1)],
    },
    {
        "category": "liquids",
        "brand": "Podonki",
        "name": "Подонки Crew 80 мг",
        "price": 450,
        "buy_price": 230,
        "badge": "",
        "strength": "80 мг",
        "specs": "Крепость: 80 мг (Extra Hard) • Объём: 30 мл • Насыщенная линейка Crew",
        "video_url": "",
        "images": ["podonki_crew", "podonki_crew1"],
        "variants": [("Лимонад", 1)],
    },
    {
        "category": "liquids",
        "brand": "Hotspot",
        "name": "Hotspot 70 мг",
        "price": 450,
        "buy_price": 250,
        "badge": "",
        "strength": "70 мг",
        "specs": "Крепость: 70 мг • Объём: 30 мл • Натуральные фруктовые миксы",
        "video_url": "",
        "images": ["hotspot", "hotspot1"],
        "variants": [("Клубника-киви-базилик", 1)],
    },
    {
        "category": "liquids",
        "brand": "Puffmi",
        "name": "Puffmi 50 мг",
        "price": 400,
        "buy_price": 160,
        "badge": "",
        "strength": "50 мг",
        "specs": "Крепость: 50 мг • Объём: 30 мл • Оригинальные вкусы Puffmi",
        "video_url": "",
        "images": ["puffmi_liq", "puffmi_liq1"],
        "variants": [("Груша-лимонад", 1)],
    },
    {
        "category": "liquids",
        "brand": "Delta",
        "name": "Delta 60 мг",
        "price": 400,
        "buy_price": 180,
        "badge": "",
        "strength": "60 мг",
        "specs": "Крепость: 60 мг • Объём: 30 мл • Фирменная серия D.L.T.A",
        "video_url": "",
        "images": ["delta_liq", "delta_liq1"],
        "variants": [("Шоколадная (Киллер Бров)", 1)],
    },

    # ---------- ОДНОРАЗКИ ----------
    {
        "category": "disposables",
        "brand": "Pillow Talk",
        "name": "Pillow Talk 40 000",
        "price": 950,
        "buy_price": 450,
        "badge": "✨ Новинка",
        "strength": "40 000 тяг",
        "specs": "Затяжек: до 40 000 • Регулировка уровня холодка • Сенсорный экран • Type-C",
        "video_url": "",
        "images": ["PIllowTANK40k", "PIllowTANK40k1"],
        "variants": [("Микс (уточнить вкус)", 2)],
    },
    {
        "category": "disposables",
        "brand": "YOOZ",
        "name": "YOOZ 25 000 / LINKX 25 000",
        "price": 850,
        "buy_price": 360,
        "badge": "🔥 Хит",
        "strength": "25 000 тяг",
        "specs": "Затяжек: до 25 000 • Анимационный дисплей • Двойной режим мощности • Type-C",
        "video_url": "",
        "images": ["YOOZ25000", "YOOZ250001"],
        "variants": [("Персик-лёд", 1), ("Яблочный лимонад", 1)],
    },
    {
        "category": "disposables",
        "brand": "Funky Lands",
        "name": "Funky Lands D 15 000",
        "price": 800,
        "buy_price": 350,
        "badge": "🔥 Хит",
        "strength": "15 000 тяг",
        "specs": "Затяжек: до 15 000 • Экран заряда и жидкости • Перезаряжаемая Type-C",
        "video_url": "",
        "images": ["FUnki_lands", "FUnki_lands1"],
        "variants": [("Двойное яблоко-лёд", 3)],
    },
    {
        "category": "disposables",
        "brand": "Geek Bar",
        "name": "Geek Bar 32 000",
        "price": 800,
        "buy_price": 300,
        "badge": "🔥 Хит",
        "strength": "32 000 тяг",
        "specs": "Затяжек: до 32 000 • Режим Pulse • Двойной сетчатый испаритель • Type-C",
        "video_url": "",
        "images": ["Geek Bar 32000", "Geek Bar 320001"],
        "variants": [("Прохладная мята", 1)],
    },
    {
        "category": "disposables",
        "brand": "Puffmi",
        "name": "Puffmi 16 000",
        "price": 800,
        "buy_price": 340,
        "badge": "",
        "strength": "16 000 тяг",
        "specs": "Затяжек: до 16 000 • Tank-дизайн • Индикатор уровня жидкости и заряда",
        "video_url": "",
        "images": ["Пафми 16000", "Пафми 160001"],
        "variants": [("Ледяной арбуз", 1)],
    },
    {
        "category": "disposables",
        "brand": "YOOZ",
        "name": "YOOZ 15 000",
        "price": 800,
        "buy_price": 290,
        "badge": "",
        "strength": "15 000 тяг",
        "specs": "Затяжек: до 15 000 • Компактный корпус • Зарядка Type-C",
        "video_url": "",
        "images": ["YOOZ15000 (1)", "YOOZ150001"],
        "variants": [("Мята", 1)],
    },
    {
        "category": "disposables",
        "brand": "Twister Bar",
        "name": "Twister Bar 9600",
        "price": 450,
        "buy_price": 230,
        "badge": "",
        "strength": "9 600 тяг",
        "specs": "Затяжек: до 9 600 • Яркая вкусопередача • Зарядка Type-C",
        "video_url": "",
        "images": ["Twister Bar 9600", "Twister Bar 96001"],
        "variants": [("Лимонадная версия", 1), ("Тропическая версия", 1), ("Фруктовая версия", 1)],
    },
    {
        "category": "disposables",
        "brand": "Geek Bar",
        "name": "Geek Bar Meloso 30 000",
        "price": 450,
        "buy_price": 300,
        "badge": "✨ Новинка",
        "strength": "30 000 тяг",
        "specs": "Затяжек: до 30 000 • Dual Mesh • Цифровой дисплей • Type-C",
        "video_url": "",
        "images": ["Geek Bar Meloso 30000", "Geek Bar Meloso 300001"],
        "variants": [("Кислый боярышник", 2)],
    },
    {
        "category": "disposables",
        "brand": "Puffmi",
        "name": "Puffmi 12 000",
        "price": 400,
        "buy_price": 330,
        "badge": "",
        "strength": "12 000 тяг",
        "specs": "Затяжек: до 12 000 • Сбалансированный вкус • Зарядка Type-C",
        "video_url": "",
        "images": ["Паффми 12000", "Паффми 120001"],
        "variants": [("Табак", 2), ("Имбирное пиво", 1)],
    },

    # ---------- РАСХОДНИКИ (ПОШТУЧНО) ----------
    {
        "category": "consumables",
        "brand": "Vaporesso",
        "name": "Картридж Vaporesso XROS 0.6Ω",
        "price": 300,
        "buy_price": 145,
        "badge": "🔥 Хит",
        "strength": "0.6 Ω • 1 шт.",
        "specs": "Сопротивление: 0.6 Ом • COREX 3.0 • Для всей серии XROS • Цена за 1 шт.",
        "video_url": "",
        "images": ["kartridj0.6", "kartridj0.61"],
        "variants": [("0.6Ω COREX 3.0 (1 шт.)", 11)],
    },
    {
        "category": "consumables",
        "brand": "Geekvape",
        "name": "Картридж Aegis Hero 5",
        "price": 300,
        "buy_price": 250,
        "badge": "",
        "strength": "Hero 5 • 1 шт.",
        "specs": "Совместимость: Geekvape Aegis Hero 5 / H45 • Цена за 1 шт.",
        "video_url": "",
        "images": ["HERO5", "HERO51"],
        "variants": [("Картридж Hero 5 (1 шт.)", 2)],
    },
    {
        "category": "consumables",
        "brand": "Smoant",
        "name": "Испаритель Smoant Pasito 2/3",
        "price": 300,
        "buy_price": 117,
        "badge": "",
        "strength": "0.15 Ω • 1 шт.",
        "specs": "Испаритель K-5 • 0.15 Ом (70–90 Вт) • Для Pasito II / III / Knight 80 • Цена за 1 шт.",
        "video_url": "",
        "images": ["Pasito2u3_ispariteli", "Pasito2u3_ispariteli1"],
        "variants": [("K-5 0.15Ω (1 шт.)", 1)],
    },

    # ---------- СНЮС ----------
    {
        "category": "snus",
        "brand": "Isterika",
        "name": "Isterika 205 мг",
        "price": 400,
        "buy_price": 200,
        "badge": "🔥 Хит",
        "strength": "205 мг",
        "specs": "Крепость: 205 мг (Lethal) • Формат пакетиков: Slim • Без табака",
        "video_url": "",
        "images": ["isterika_snus", "isterika_snus1"],
        "variants": [("Ледяная мята", 1), ("Кислый Skittles", 1), ("Малина-смородина", 1), ("Виноград-энергетик", 1)],
    },
    {
        "category": "snus",
        "brand": "Delta",
        "name": "Снюс Delta",
        "price": 400,
        "buy_price": 180,
        "badge": "✨ Новинка",
        "strength": "150–200 мг",
        "specs": "Крепость: 150–200 мг • Тонизирующий эффект • Формат: Slim",
        "video_url": "",
        "images": ["snus_delta", "snus_delta1"],
        "variants": [("Адреналин Hot Effect", 2), ("Адреналин Раш Экстра", 1)],
    },
    {
        "category": "snus",
        "brand": "Adrenaline",
        "name": "Снюс Adrenaline",
        "price": 400,
        "buy_price": 180,
        "badge": "",
        "strength": "150 мг",
        "specs": "Крепость: 150 мг • Освежающие и энергетические вкусы • Формат: Slim",
        "video_url": "",
        "images": ["snus_adrenaline", "snus_adrenaline1"],
        "variants": [("Vitamin Power", 1), ("Energy Power", 1), ("Pepsi", 1)],
    },
]


# === [ANCHOR: 04_IMAGE_ALIASES] ===
IMAGE_ALIASES = {
    "PASITO21": ["PASITO21", "passito-3-500x400", "passito-3-5-500x400", "passito-3-6-500x400"],
    "XROS5mini1": ["XROS5mini1", "xros5mini"],
    "XROS5mini2": ["XROS5mini2", "XROS5miniLim"],
    "XROS51": ["XROS51", "XROS5LIM"],
    "SKALA50MG1": ["SKALA50MG1", "SKALAENERDGY"],
    "CATSWILLEXTAHARD": ["CATSWILLEXTAHARD", "catswill", "catskill"],
    "YOOZ250001": ["YOOZ250001", "YOOZ25000 (1)"],
    "YOOZ15000 (1)": ["YOOZ15000 (1)", "YOOZ15000"],
    "FUnki_lands1": ["FUnki_lands1", "FUnki_land1s"],
    "HERO5": ["HERO5", "kartridj_hero5"],
    "HERO51": ["HERO51", "HERO5CRYSTAL"],
    "Geek Bar 32000": ["Geek Bar 32000", "geek_bar_32000"],
    "Geek Bar Meloso 30000": ["Geek Bar Meloso 30000", "geek_bar_meloso"],
    "Twister Bar 9600": ["Twister Bar 9600", "twister_bar_9600"],
    "Пафми 16000": ["Пафми 16000", "Паффми 16000", "puffmi_16000"],
    "Паффми 12000": ["Паффми 12000", "puffmi_12000"],
    "podonki_hysteria": ["podonki_hysteria", "podonki_isterika"],
}


# === [ANCHOR: 05_DATABASE] ===
def now_local() -> datetime:
    return datetime.now(CHELYABINSK_TZ)


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def migrate_db(conn: sqlite3.Connection):
    """Безопасное добавление новых колонок без потери существующих данных."""
    cur = conn.cursor()
    migrations = [
        ("products", "brand", "ALTER TABLE products ADD COLUMN brand TEXT DEFAULT ''"),
        ("products", "strength", "ALTER TABLE products ADD COLUMN strength TEXT DEFAULT ''"),
        ("products", "specs", "ALTER TABLE products ADD COLUMN specs TEXT DEFAULT ''"),
        ("products", "video_url", "ALTER TABLE products ADD COLUMN video_url TEXT DEFAULT ''"),
        ("products", "images_json", "ALTER TABLE products ADD COLUMN images_json TEXT NOT NULL DEFAULT '[]'"),
        ("products", "is_active", "ALTER TABLE products ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1"),
        ("products", "sort_order", "ALTER TABLE products ADD COLUMN sort_order INTEGER NOT NULL DEFAULT 0"),
        ("variants", "image", "ALTER TABLE variants ADD COLUMN image TEXT DEFAULT ''"),
        ("users", "preferred_point", "ALTER TABLE users ADD COLUMN preferred_point TEXT DEFAULT 'teatr_chtz'"),
        ("users", "age_verified", "ALTER TABLE users ADD COLUMN age_verified INTEGER NOT NULL DEFAULT 0"),
        ("users", "bonus_balance", "ALTER TABLE users ADD COLUMN bonus_balance INTEGER NOT NULL DEFAULT 0"),
        ("orders", "district", "ALTER TABLE orders ADD COLUMN district TEXT DEFAULT ''"),
        ("orders", "delivery_date", "ALTER TABLE orders ADD COLUMN delivery_date TEXT DEFAULT 'Сегодня'"),
        ("orders", "time_slot", "ALTER TABLE orders ADD COLUMN time_slot TEXT DEFAULT 'В ближайшее время'"),
        ("orders", "payment_method", "ALTER TABLE orders ADD COLUMN payment_method TEXT DEFAULT 'Наличные'"),
        ("orders", "promo_code", "ALTER TABLE orders ADD COLUMN promo_code TEXT DEFAULT ''"),
        ("orders", "discount_amount", "ALTER TABLE orders ADD COLUMN discount_amount INTEGER NOT NULL DEFAULT 0"),
        ("orders", "bonus_used", "ALTER TABLE orders ADD COLUMN bonus_used INTEGER NOT NULL DEFAULT 0"),
        ("orders", "bonus_earned", "ALTER TABLE orders ADD COLUMN bonus_earned INTEGER NOT NULL DEFAULT 0"),
    ]
    for table, col, ddl in migrations:
        existing = {r["name"] for r in cur.execute(f"PRAGMA table_info({table})").fetchall()}
        if col not in existing:
            cur.execute(ddl)
            logger.info("Миграция БД: добавлена колонка %s.%s", table, col)
    conn.commit()


def init_db():
    conn = get_db()
    conn.execute("PRAGMA journal_mode = WAL")
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            brand TEXT DEFAULT '',
            name TEXT NOT NULL,
            price INTEGER NOT NULL,
            buy_price INTEGER NOT NULL DEFAULT 0,
            badge TEXT DEFAULT '',
            strength TEXT DEFAULT '',
            specs TEXT DEFAULT '',
            video_url TEXT DEFAULT '',
            image TEXT NOT NULL,
            images_json TEXT NOT NULL DEFAULT '[]',
            views_count INTEGER DEFAULT 0,
            is_active INTEGER NOT NULL DEFAULT 1,
            sort_order INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS variants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            image TEXT DEFAULT '',
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT DEFAULT '',
            first_name TEXT DEFAULT '',
            preferred_point TEXT DEFAULT 'teatr_chtz',
            age_verified INTEGER NOT NULL DEFAULT 0,
            bonus_balance INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            last_seen TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS favorites (
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            PRIMARY KEY (user_id, product_id),
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS promo_codes (
            code TEXT PRIMARY KEY,
            discount_type TEXT NOT NULL DEFAULT 'percent',
            discount_value INTEGER NOT NULL DEFAULT 0,
            min_order INTEGER NOT NULL DEFAULT 0,
            usage_limit INTEGER NOT NULL DEFAULT 0,
            used_count INTEGER NOT NULL DEFAULT 0,
            expires_at TEXT DEFAULT '',
            is_active INTEGER NOT NULL DEFAULT 1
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
            district TEXT DEFAULT '',
            pickup_point TEXT NOT NULL,
            delivery_date TEXT DEFAULT 'Сегодня',
            time_slot TEXT DEFAULT 'В ближайшее время',
            payment_method TEXT DEFAULT 'Наличные',
            promo_code TEXT DEFAULT '',
            discount_amount INTEGER NOT NULL DEFAULT 0,
            bonus_used INTEGER NOT NULL DEFAULT 0,
            bonus_earned INTEGER NOT NULL DEFAULT 0,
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

        CREATE TABLE IF NOT EXISTS meta (
            key TEXT PRIMARY KEY,
            val TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_variants_product ON variants(product_id);
        CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id);
        CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(created_at);
        CREATE INDEX IF NOT EXISTS idx_visits_date ON visits(visit_date);
        CREATE INDEX IF NOT EXISTS idx_views_user ON product_views(user_id);
        CREATE INDEX IF NOT EXISTS idx_views_date ON product_views(view_date);
        CREATE INDEX IF NOT EXISTS idx_reviews_product ON reviews(product_id);
        """
    )

    migrate_db(conn)

    if cur.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
        for sort_idx, item in enumerate(INITIAL_CATALOG, start=1):
            imgs = item.get("images") or [item.get("image", "kosmos"), f"{item.get('image', 'kosmos')}1"]
            cur.execute(
                """
                INSERT INTO products (
                    category, brand, name, price, buy_price, badge,
                    strength, specs, video_url, image, images_json, is_active, sort_order
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                """,
                (
                    item["category"].strip(),
                    item.get("brand", "").strip(),
                    item["name"].strip(),
                    int(item["price"]),
                    int(item["buy_price"]),
                    item.get("badge", "").strip(),
                    item.get("strength", "").strip(),
                    item.get("specs", "").strip(),
                    item.get("video_url", "").strip(),
                    imgs[0].strip(),
                    json.dumps([x.strip() for x in imgs], ensure_ascii=False),
                    sort_idx,
                ),
            )
            prod_id = cur.lastrowid
            for v_name, v_stock in item["variants"]:
                cur.execute(
                    "INSERT INTO variants (product_id, name, stock) VALUES (?, ?, ?)",
                    (prod_id, v_name.strip(), int(v_stock)),
                )
        conn.commit()
        logger.info("Каталог инициализирован: %d линеек.", len(INITIAL_CATALOG))

    conn.close()


def upsert_user(
    user_id: int,
    username: str = "",
    first_name: str = "",
    preferred_point: str | None = None,
    age_verified: bool | None = None,
):
    if not user_id:
        return
    now = now_local().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db()
    cur = conn.cursor()
    exists = cur.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,)).fetchone()
    if exists:
        updates = ["username = ?", "first_name = ?", "last_seen = ?"]
        params = [username.strip(), first_name.strip(), now]
        if preferred_point is not None:
            updates.append("preferred_point = ?")
            params.append(preferred_point.strip())
        if age_verified is not None:
            updates.append("age_verified = ?")
            params.append(1 if age_verified else 0)
        params.append(user_id)
        cur.execute(f"UPDATE users SET {', '.join(updates)} WHERE user_id = ?", params)
    else:
        cur.execute(
            """
            INSERT INTO users (user_id, username, first_name, preferred_point, age_verified, bonus_balance, created_at, last_seen)
            VALUES (?, ?, ?, ?, ?, 0, ?, ?)
            """,
            (
                user_id,
                username.strip(),
                first_name.strip(),
                (preferred_point or "teatr_chtz").strip(),
                1 if age_verified else 0,
                now,
                now,
            ),
        )
    conn.commit()
    conn.close()


# === [ANCHOR: 06_IMAGES_AND_HELPERS] ===
def calc_user_rank(total_spent: int) -> tuple[str, int]:
    if total_spent >= 10000:
        return "VIP", 0
    if total_spent >= 3000:
        return "Свой", 10000 - total_spent
    return "Гость", 3000 - total_spent


def evaluate_promo(conn: sqlite3.Connection, code: str, subtotal: int) -> tuple[bool, int, str]:
    """Проверяет промокод и возвращает (ok, discount_rub, message)."""
    clean_code = code.strip().upper()
    if not clean_code:
        return False, 0, "Промокод не указан"

    row = conn.execute("SELECT * FROM promo_codes WHERE code = ?", (clean_code,)).fetchone()
    if not row or not row["is_active"]:
        return False, 0, "Промокод не найден или отключён"

    if row["expires_at"]:
        today = now_local().strftime("%Y-%m-%d")
        if today > row["expires_at"]:
            return False, 0, "Срок действия промокода истёк"

    if row["usage_limit"] > 0 and row["used_count"] >= row["usage_limit"]:
        return False, 0, "Лимит использований промокода исчерпан"

    if subtotal < row["min_order"]:
        return False, 0, f"Промокод действует от {row['min_order']} ₽"

    if row["discount_type"] == "percent":
        discount = int(subtotal * min(90, max(0, row["discount_value"])) / 100)
    else:
        discount = min(subtotal, max(0, row["discount_value"]))

    return True, discount, f"Скидка -{discount} ₽ применена"


def find_image_file(requested_name: str) -> Path | None:
    clean = unquote(requested_name).strip()
    candidates = IMAGE_ALIASES.get(clean, [clean])
    exts = ["", ".webp", ".png", ".jpg", ".jpeg", ".gif", ".ng", ".WEBP", ".PNG", ".JPG", ".JPEG"]

    for directory in (IMAGES_DIR, BASE_DIR):
        if not directory.exists():
            continue
        files = [f for f in directory.iterdir() if f.is_file()]
        files_map = {f.name.lower(): f for f in files}
        stems_map = {f.stem.lower(): f for f in files}
        for cand in candidates:
            low = cand.lower()
            stem_low = Path(cand).stem.lower()
            if low in files_map:
                return files_map[low]
            if low in stems_map:
                return stems_map[low]
            if stem_low in stems_map:
                return stems_map[stem_low]
            for ext in exts:
                if (low + ext.lower()) in files_map:
                    return files_map[low + ext.lower()]
    return None


def svg_placeholder(title: str) -> str:
    safe = (title or "KOSMOS").replace("&", "").replace("<", "").replace(">", "")[:24]
    is_banner = safe.lower().startswith(("cat_", "promo_"))
    w, h = (800, 500) if is_banner else (600, 600)
    cy = 215 if is_banner else 255
    ty1 = 340 if is_banner else 390
    ty2 = 375 if is_banner else 425
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1b1530"/>
      <stop offset="100%" stop-color="#0e0e16"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#g)"/>
  <circle cx="{w // 2}" cy="{cy}" r="68" fill="#8b5cf6" fill-opacity="0.16" stroke="#8b5cf6" stroke-opacity="0.55" stroke-width="2.5"/>
  <text x="{w // 2}" y="{cy + 18}" text-anchor="middle" fill="#c4b5fd" font-family="sans-serif" font-size="48" font-weight="700">K</text>
  <text x="{w // 2}" y="{ty1}" text-anchor="middle" fill="#d4d4d8" font-family="sans-serif" font-size="22" font-weight="700">{safe}</text>
  <text x="{w // 2}" y="{ty2}" text-anchor="middle" fill="#71717a" font-family="sans-serif" font-size="15">KOSMOS SHOP</text>
</svg>"""


# === [ANCHOR: 07_STATS_AND_BACKUP] ===
def create_hot_backup() -> Path | None:
    """Создаёт консистентную копию shop.db в папке backups/ и удаляет копии старше 14 дней."""
    try:
        BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
        day_str = now_local().strftime("%Y-%m-%d")
        dest_path = BACKUPS_DIR / f"shop_backup_{day_str}.db"

        src = sqlite3.connect(DB_PATH)
        dst = sqlite3.connect(dest_path)
        with dst:
            src.backup(dst)
        dst.close()
        src.close()

        cutoff = now_local() - timedelta(days=BACKUP_KEEP_DAYS)
        for old_file in BACKUPS_DIR.glob("shop_backup_*.db"):
            if datetime.fromtimestamp(old_file.stat().st_mtime, tz=CHELYABINSK_TZ) < cutoff:
                old_file.unlink(missing_ok=True)

        logger.info("Создан ежедневный бэкап БД: %s", dest_path.name)
        return dest_path
    except Exception as e:
        logger.error("Ошибка создания бэкапа БД: %s", e)
        return None


def build_stats_text(for_date: str | None = None) -> str:
    today = for_date or now_local().strftime("%Y-%m-%d")
    conn = get_db()
    cur = conn.cursor()

    total_users = cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    new_today = cur.execute("SELECT COUNT(*) FROM users WHERE created_at LIKE ?", (f"{today}%",)).fetchone()[0]
    visits_today = cur.execute("SELECT COUNT(*) FROM visits WHERE visit_date = ?", (today,)).fetchone()[0]
    unique_today = cur.execute(
        "SELECT COUNT(DISTINCT user_id) FROM visits WHERE visit_date = ? AND user_id > 0", (today,)
    ).fetchone()[0]

    orders_today = cur.execute(
        """
        SELECT COUNT(*), COALESCE(SUM(total_price), 0), COALESCE(SUM(total_profit), 0)
        FROM orders WHERE created_at LIKE ? AND status != 'cancelled'
        """,
        (f"{today}%",),
    ).fetchone()
    orders_all = cur.execute(
        """
        SELECT COUNT(*), COALESCE(SUM(total_price), 0), COALESCE(SUM(total_profit), 0)
        FROM orders WHERE status != 'cancelled'
        """
    ).fetchone()
    pending_cnt = cur.execute("SELECT COUNT(*) FROM orders WHERE status IN ('new', 'shipped')").fetchone()[0]
    avg_check = int(orders_all[1] / orders_all[0]) if orders_all[0] else 0

    top_today = cur.execute(
        """
        SELECT p.name, COUNT(pv.id) AS cnt
        FROM product_views pv JOIN products p ON p.id = pv.product_id
        WHERE pv.view_date = ?
        GROUP BY pv.product_id ORDER BY cnt DESC LIMIT 5
        """,
        (today,),
    ).fetchall()

    top_all = cur.execute(
        "SELECT name, views_count FROM products WHERE views_count > 0 ORDER BY views_count DESC LIMIT 5"
    ).fetchall()

    low_variants = cur.execute(
        """
        SELECT p.name AS pname, v.name AS vname, v.stock
        FROM variants v JOIN products p ON p.id = v.product_id
        WHERE p.is_active = 1 AND v.stock <= 2
        ORDER BY v.stock ASC, p.id ASC LIMIT 12
        """
    ).fetchall()

    rev_stat = cur.execute("SELECT COUNT(*), COALESCE(AVG(rating), 0) FROM reviews").fetchone()
    conn.close()

    top_today_str = "\n".join(f"  {i+1}. {r['name']} — <b>{r['cnt']}</b>" for i, r in enumerate(top_today)) or "  пока нет"
    top_all_str = "\n".join(f"  {i+1}. {r['name']} — <b>{r['views_count']}</b>" for i, r in enumerate(top_all)) or "  пока нет"
    low_str = "\n".join(f"  • {r['pname']} ({r['vname']}): <b>{r['stock']} шт.</b>" for r in low_variants) or "  всё в запасе"

    return (
        f"📊 <b>Статистика KOSMOS SHOP ({today})</b>\n\n"
        f"👥 <b>Пользователи:</b> {total_users} (новых сегодня: +{new_today})\n"
        f"👀 <b>Визитов сегодня:</b> {visits_today} (уникальных: {unique_today})\n"
        f"⭐ <b>Отзывы:</b> {rev_stat[0]} (средний: {round(rev_stat[1], 1) if rev_stat[0] else 5.0})\n"
        f"⏳ <b>В работе (не выданы):</b> {pending_cnt} зак.\n\n"
        f"💰 <b>Сегодня:</b> {orders_today[0]} шт. | Выручка: <b>{orders_today[1]} ₽</b> | Маржа: <b>+{orders_today[2]} ₽</b>\n"
        f"🏦 <b>Всего:</b> {orders_all[0]} шт. | Выручка: <b>{orders_all[1]} ₽</b> | Маржа: <b>+{orders_all[2]} ₽</b>\n"
        f"🧾 <b>Средний чек:</b> {avg_check} ₽\n\n"
        f"🔥 <b>Топ просмотров сегодня:</b>\n{top_today_str}\n\n"
        f"🏆 <b>Топ просмотров за всё время:</b>\n{top_all_str}\n\n"
        f"⚠️ <b>Низкий остаток (≤2 шт.):</b>\n{low_str}"
    )


# === [ANCHOR: 08_BOT_ADMIN] ===
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)


class BroadcastState(StatesGroup):
    waiting_content = State()
    confirming = State()


def shop_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🛍 Открыть KOSMOS SHOP", web_app=WebAppInfo(url=WEBAPP_URL))]]
    )


def order_admin_keyboard(order_id: int, status: str = "new") -> InlineKeyboardMarkup | None:
    if status == "new":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🚗 Выехал / Жду на точке", callback_data=f"order_ship:{order_id}")],
                [
                    InlineKeyboardButton(text="✅ Выдан (+бонусы)", callback_data=f"order_done:{order_id}"),
                    InlineKeyboardButton(text="❌ Отменить", callback_data=f"order_cancel:{order_id}"),
                ],
            ]
        )
    if status == "shipped":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="✅ Выдан (+бонусы)", callback_data=f"order_done:{order_id}"),
                    InlineKeyboardButton(text="❌ Отменить", callback_data=f"order_cancel:{order_id}"),
                ],
            ]
        )
    return None


@router.message(Command("start"))
async def cmd_start(message: Message):
    u = message.from_user
    upsert_user(u.id, u.username or "", u.first_name or "")
    text = (
        f"👋 Привет, <b>{u.first_name or 'друг'}</b>!\n\n"
        "Добро пожаловать в <b>KOSMOS SHOP</b> — Челябинск.\n"
        "• Актуальное наличие по вкусам и цветам\n"
        "• Карта точек встречи по всему городу\n"
        "• Кэшбэк 5% бонусами с каждого заказа\n"
        "• Оплата наличными или переводом (СБП)\n\n"
        "👇 Нажми на кнопку ниже, чтобы открыть витрину:"
    )
    if u.id == ADMIN_ID:
        text += (
            "\n\n🛡 <b>Панель администратора:</b>\n"
            "/stats — аналитика, маржа, низкий остаток\n"
            "/orders — заказы и управление статусами\n"
            "/stock [категория] — склад и [v:ID] вкусов\n"
            "/setprice &lt;id&gt; &lt;цена&gt; | /setbuy &lt;id&gt; &lt;закуп&gt;\n"
            "/setstock &lt;v_id&gt; &lt;кол-во&gt; | /addvariant &lt;id&gt; &lt;шт&gt; &lt;вкус&gt;\n"
            "/toggle &lt;id&gt; — скрыть / показать товар\n"
            "/addpromo &lt;код&gt; &lt;percent|fixed&gt; &lt;знач&gt; [лимит]\n"
            "/promos | /delpromo &lt;код&gt;\n"
            "/checkimages — проверка всех фото в images/\n"
            "/post — рассылка всем пользователям\n"
            "/export — выгрузка заказов в CSV\n"
            "/backup — скачать копию shop.db"
        )
    await message.answer(text, reply_markup=shop_keyboard())


@router.message(Command("stats", "report"))
async def cmd_stats(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer(build_stats_text())


@router.message(Command("orders"))
async def cmd_orders(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    conn = get_db()
    rows = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 10").fetchall()
    conn.close()
    if not rows:
        await message.answer("📭 Заказов пока нет.")
        return

    status_map = {"new": "🟡 Новый", "shipped": "🚗 В пути / На точке", "completed": "✅ Выдан", "cancelled": "❌ Отменён"}
    for r in rows:
        items = json.loads(r["items_json"])
        items_str = "\n".join(f"  • {i['product_name']} ({i['variant_name']}) × {i['qty']}" for i in items)
        user_link = f"@{r['username']}" if r["username"] else r["customer_name"]
        disc_parts = []
        if r["promo_code"]:
            disc_parts.append(f"промо {r['promo_code']} (-{r['discount_amount']} ₽)")
        if r["bonus_used"]:
            disc_parts.append(f"бонусы -{r['bonus_used']} ₽")
        disc_line = f"🎟 Скидки: {', '.join(disc_parts)}\n" if disc_parts else ""

        txt = (
            f"<b>Заказ #{r['id']}</b> — {status_map.get(r['status'], r['status'])}\n"
            f"👤 {user_link} | 🕒 {r['created_at']}\n"
            f"📍 {r['pickup_point']}\n"
            f"⏰ {r['delivery_date']}, {r['time_slot']} | 💳 {r['payment_method']}\n"
            f"{disc_line}"
            + (f"💬 {r['comment']}\n" if r["comment"] else "")
            + f"{items_str}\n"
            f"💵 <b>{r['total_price']} ₽</b> (маржа +{r['total_profit']} ₽)"
        )
        await message.answer(txt, reply_markup=order_admin_keyboard(r["id"], r["status"]))


@router.message(Command("stock"))
async def cmd_stock(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = (message.text or "").split(maxsplit=1)
    cat_filter = parts[1].strip().lower() if len(parts) > 1 else None

    conn = get_db()
    if cat_filter:
        products = conn.execute(
            "SELECT * FROM products WHERE category = ? ORDER BY sort_order, id", (cat_filter,)
        ).fetchall()
    else:
        products = conn.execute("SELECT * FROM products ORDER BY category, sort_order, id").fetchall()

    total_retail, total_buy, total_units = 0, 0, 0
    lines = ["📦 <b>Склад (#ID товара | [v:ID] вкуса):</b>\n"]
    for p in products:
        variants = conn.execute("SELECT id, name, stock FROM variants WHERE product_id = ? ORDER BY id", (p["id"],)).fetchall()
        st = sum(v["stock"] for v in variants)
        total_units += st
        total_retail += st * p["price"]
        total_buy += st * p["buy_price"]
        vis = "" if p["is_active"] else " [СКРЫТ]"
        lines.append(f"<b>#{p['id']} {p['name']}</b>{vis} — {p['price']} ₽ (закуп {p['buy_price']} ₽ | {st} шт.)")
        for v in variants:
            mark = "•" if v["stock"] > 0 else "▫️"
            lines.append(f"   {mark} [v:{v['id']}] {v['name']}: {v['stock']} шт.")
    conn.close()

    lines.append(
        f"\n📊 <b>Итого:</b> {total_units} шт. | Розница: <b>{total_retail:,} ₽</b> | "
        f"Закуп: <b>{total_buy:,} ₽</b> | Потенц. маржа: <b>+{total_retail - total_buy:,} ₽</b>".replace(",", " ")
    )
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
    parts = (message.text or "").split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        await message.answer("Формат: <code>/setprice &lt;id_товара&gt; &lt;цена&gt;</code>")
        return
    pid, price = int(parts[1]), int(parts[2])
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE products SET price = ? WHERE id = ?", (price, pid))
    ok = cur.rowcount
    conn.commit()
    conn.close()
    await message.answer(f"✅ Цена товара #{pid} обновлена на <b>{price} ₽</b>." if ok else "❌ Товар не найден.")


@router.message(Command("setbuy"))
async def cmd_setbuy(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = (message.text or "").split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        await message.answer("Формат: <code>/setbuy &lt;id_товара&gt; &lt;закуп&gt;</code>")
        return
    pid, buy = int(parts[1]), int(parts[2])
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE products SET buy_price = ? WHERE id = ?", (buy, pid))
    ok = cur.rowcount
    conn.commit()
    conn.close()
    await message.answer(f"✅ Закуп товара #{pid} обновлён на <b>{buy} ₽</b>." if ok else "❌ Товар не найден.")


@router.message(Command("setstock"))
async def cmd_setstock(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = (message.text or "").split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        await message.answer("Формат: <code>/setstock &lt;id_вкуса&gt; &lt;кол-во&gt;</code> (смотри [v:ID] в /stock)")
        return
    vid, qty = int(parts[1]), int(parts[2])
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE variants SET stock = ? WHERE id = ?", (qty, vid))
    ok = cur.rowcount
    conn.commit()
    conn.close()
    await message.answer(f"✅ Остаток [v:{vid}] изменён на <b>{qty} шт.</b>" if ok else "❌ Вариант не найден.")


@router.message(Command("addvariant"))
async def cmd_addvariant(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = (message.text or "").split(maxsplit=3)
    if len(parts) < 4 or not parts[1].isdigit() or not parts[2].isdigit():
        await message.answer("Формат: <code>/addvariant &lt;id_товара&gt; &lt;кол-во&gt; &lt;Название вкуса&gt;</code>")
        return
    pid, qty, vname = int(parts[1]), int(parts[2]), parts[3].strip()
    conn = get_db()
    cur = conn.cursor()
    prod = cur.execute("SELECT name FROM products WHERE id = ?", (pid,)).fetchone()
    if not prod:
        conn.close()
        await message.answer("❌ Товар с таким ID не найден.")
        return
    cur.execute("INSERT INTO variants (product_id, name, stock) VALUES (?, ?, ?)", (pid, vname, qty))
    vid = cur.lastrowid
    conn.commit()
    conn.close()
    await message.answer(f"✅ В <b>{prod['name']}</b> добавлен вкус [v:{vid}] «{vname}» ({qty} шт.).")


@router.message(Command("toggle"))
async def cmd_toggle(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Формат: <code>/toggle &lt;id_товара&gt;</code>")
        return
    pid = int(parts[1])
    conn = get_db()
    cur = conn.cursor()
    row = cur.execute("SELECT name, is_active FROM products WHERE id = ?", (pid,)).fetchone()
    if not row:
        conn.close()
        await message.answer("❌ Товар не найден.")
        return
    new_state = 0 if row["is_active"] else 1
    cur.execute("UPDATE products SET is_active = ? WHERE id = ?", (new_state, pid))
    conn.commit()
    conn.close()
    await message.answer(f"{'👁 Показан' if new_state else '🙈 Скрыт'}: <b>#{pid} {row['name']}</b>")


@router.message(Command("addpromo"))
async def cmd_addpromo(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = (message.text or "").split()
    if len(parts) < 4 or parts[2].lower() not in ("percent", "fixed") or not parts[3].isdigit():
        await message.answer(
            "Формат: <code>/addpromo КОД percent|fixed ЗНАЧЕНИЕ [лимит] [мин_сумма]</code>\n"
            "Пример: <code>/addpromo KOSMOS10 percent 10 50 500</code>"
        )
        return
    code = parts[1].strip().upper()
    dtype = parts[2].lower()
    dval = int(parts[3])
    limit = int(parts[4]) if len(parts) > 4 and parts[4].isdigit() else 0
    min_ord = int(parts[5]) if len(parts) > 5 and parts[5].isdigit() else 0

    conn = get_db()
    conn.execute(
        """
        INSERT INTO promo_codes (code, discount_type, discount_value, min_order, usage_limit, used_count, is_active)
        VALUES (?, ?, ?, ?, ?, 0, 1)
        ON CONFLICT(code) DO UPDATE SET
            discount_type=excluded.discount_type,
            discount_value=excluded.discount_value,
            min_order=excluded.min_order,
            usage_limit=excluded.usage_limit,
            is_active=1
        """,
        (code, dtype, dval, min_ord, limit),
    )
    conn.commit()
    conn.close()
    val_str = f"{dval}%" if dtype == "percent" else f"{dval} ₽"
    await message.answer(f"🎟 Промокод <b>{code}</b> создан: скидка <b>{val_str}</b> (лимит: {limit or '∞'}, от {min_ord} ₽).")


@router.message(Command("promos"))
async def cmd_promos(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    conn = get_db()
    rows = conn.execute("SELECT * FROM promo_codes ORDER BY is_active DESC, code ASC").fetchall()
    conn.close()
    if not rows:
        await message.answer("🎟 Промокодов пока нет. Создай через /addpromo.")
        return
    lines = ["🎟 <b>Промокоды:</b>\n"]
    for r in rows:
        st = "✅" if r["is_active"] else "⛔"
        val = f"{r['discount_value']}%" if r["discount_type"] == "percent" else f"{r['discount_value']} ₽"
        lim = f"{r['used_count']}/{r['usage_limit']}" if r["usage_limit"] else f"{r['used_count']}/∞"
        lines.append(f"{st} <code>{r['code']}</code> — {val} | исп: {lim} | от {r['min_order']} ₽")
    await message.answer("\n".join(lines))


@router.message(Command("delpromo"))
async def cmd_delpromo(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = (message.text or "").split()
    if len(parts) != 2:
        await message.answer("Формат: <code>/delpromo КОД</code>")
        return
    code = parts[1].strip().upper()
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE promo_codes SET is_active = 0 WHERE code = ?", (code,))
    ok = cur.rowcount
    conn.commit()
    conn.close()
    await message.answer(f"⛔ Промокод <b>{code}</b> отключён." if ok else "❌ Промокод не найден.")


@router.message(Command("checkimages"))
async def cmd_checkimages(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    missing_banners, found_banners = [], 0
    for item in CATEGORY_META + PROMO_BANNERS:
        if find_image_file(item["cover"]):
            found_banners += 1
        else:
            missing_banners.append(f"• <code>{item['cover']}</code> ({item['title']})")

    conn = get_db()
    rows = conn.execute("SELECT name, image, images_json FROM products ORDER BY id").fetchall()
    conn.close()

    missing_slot1, missing_slot2, found_prod = [], [], 0
    for r in rows:
        imgs = json.loads(r["images_json"]) if r["images_json"] else [r["image"], f"{r['image']}1"]
        if len(imgs) < 2:
            imgs = [r["image"], f"{r['image']}1"]
        if find_image_file(imgs[0]):
            found_prod += 1
        else:
            missing_slot1.append(f"• <code>{imgs[0]}</code> ({r['name']})")
        if find_image_file(imgs[1]):
            found_prod += 1
        else:
            missing_slot2.append(f"• <code>{imgs[1]}</code> ({r['name']})")

    msg = (
        f"🖼 <b>Аудит картинок в images/</b>\n\n"
        f"📌 Баннеры и разделы: <b>{found_banners}/{len(CATEGORY_META) + len(PROMO_BANNERS)}</b>\n"
        + ("\n".join(missing_banners) if missing_banners else "✅ Все обложки загружены!")
        + f"\n\n📦 Слоты товаров (2 фото на товар): <b>{found_prod}/{len(rows) * 2}</b>\n\n"
        f"<b>Не хватает 1-го фото ({len(missing_slot1)}):</b>\n"
        + ("\n".join(missing_slot1) if missing_slot1 else "✅ Все главные фото на месте!")
        + f"\n\n<b>Не хватает 2-го фото ({len(missing_slot2)}):</b>\n"
        + ("\n".join(missing_slot2[:20]) if missing_slot2 else "✅ Все вторые фото на месте!")
    )
    if len(missing_slot2) > 20:
        msg += f"\n... и ещё {len(missing_slot2) - 20} шт."
    await message.answer(msg)


@router.message(Command("backup"))
async def cmd_backup(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    path = create_hot_backup()
    if not path or not path.exists():
        await message.answer("❌ Не удалось создать резервную копию.")
        return
    await message.answer_document(FSInputFile(path, filename=path.name), caption=f"💾 Резервная копия БД ({path.name})")


@router.message(Command("export"))
async def cmd_export(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    conn = get_db()
    rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    conn.close()

    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=";")
    writer.writerow(
        ["ID", "Дата", "Статус", "Клиент", "Username", "Точка", "День", "Время", "Оплата",
         "Промокод", "Скидка", "Бонусы", "Итого", "Маржа", "Состав", "Комментарий"]
    )
    for r in rows:
        items = json.loads(r["items_json"])
        items_str = ", ".join(f"{i['product_name']} ({i['variant_name']}) x{i['qty']}" for i in items)
        writer.writerow([
            r["id"], r["created_at"], r["status"], r["customer_name"], r["username"],
            r["pickup_point"], r["delivery_date"], r["time_slot"], r["payment_method"],
            r["promo_code"], r["discount_amount"], r["bonus_used"],
            r["total_price"], r["total_profit"], items_str, r["comment"],
        ])
    data = buf.getvalue().encode("utf-8-sig")
    ts = now_local().strftime("%Y-%m-%d")
    await message.answer_document(
        BufferedInputFile(data, filename=f"kosmos_orders_{ts}.csv"),
        caption=f"📑 Выгрузка заказов ({len(rows)} шт.)",
    )


# === [ANCHOR: 09_BOT_BROADCAST_AND_CALLBACKS] ===
@router.message(Command("post"))
async def cmd_post(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.set_state(BroadcastState.waiting_content)
    await message.answer("📢 Пришли текст, фото или видео для рассылки всем пользователям (или /cancel).")


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.clear()
    await message.answer("❌ Отменено.")


@router.message(BroadcastState.waiting_content)
async def broadcast_preview(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.update_data(chat_id=message.chat.id, message_id=message.message_id)
    conn = get_db()
    cnt = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text=f"✅ Отправить ({cnt} чел.)", callback_data="bc_send"),
            InlineKeyboardButton(text="❌ Отмена", callback_data="bc_cancel"),
        ]]
    )
    await state.set_state(BroadcastState.confirming)
    await message.answer("Подтверди отправку рассылки (к посту добавится кнопка магазина):", reply_markup=kb)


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
    conn = get_db()
    user_ids = [r[0] for r in conn.execute("SELECT user_id FROM users").fetchall()]
    conn.close()

    await call.message.edit_text(f"🚀 Рассылка на {len(user_ids)} пользователей...")
    sent, failed = 0, 0
    kb = shop_keyboard()
    for uid in user_ids:
        try:
            await bot.copy_message(chat_id=uid, from_chat_id=data["chat_id"], message_id=data["message_id"], reply_markup=kb)
            sent += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)
    await call.message.answer(f"✅ <b>Рассылка завершена!</b>\nДоставлено: <b>{sent}</b> | Недоступно: <b>{failed}</b>")


@router.callback_query(F.data.startswith("order_ship:"))
async def cb_order_ship(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        return
    oid = int(call.data.split(":")[1])
    conn = get_db()
    row = conn.execute("SELECT user_id, status, pickup_point FROM orders WHERE id = ?", (oid,)).fetchone()
    if not row or row["status"] != "new":
        conn.close()
        await call.answer("Статус уже изменён")
        return
    conn.execute("UPDATE orders SET status = 'shipped' WHERE id = ?", (oid,))
    conn.commit()
    conn.close()

    await call.answer("Клиенту отправлено уведомление 🚗")
    try:
        await call.message.edit_reply_markup(reply_markup=order_admin_keyboard(oid, "shipped"))
    except Exception:
        pass
    if row["user_id"]:
        try:
            await bot.send_message(
                row["user_id"],
                f"🚗 <b>Заказ #{oid}: менеджер выехал / ждёт на точке!</b>\n📍 Точка: <b>{row['pickup_point']}</b>",
            )
        except Exception:
            pass


@router.callback_query(F.data.startswith("order_done:"))
async def cb_order_done(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        return
    oid = int(call.data.split(":")[1])
    conn = get_db()
    cur = conn.cursor()
    cur.execute("BEGIN IMMEDIATE")
    row = cur.execute("SELECT user_id, status, total_price, bonus_earned FROM orders WHERE id = ?", (oid,)).fetchone()
    if not row or row["status"] in ("completed", "cancelled"):
        conn.rollback()
        conn.close()
        await call.answer("Заказ уже закрыт")
        return

    earned = int(row["total_price"] * BONUS_CASHBACK_PERCENT / 100)
    cur.execute("UPDATE orders SET status = 'completed', bonus_earned = ? WHERE id = ?", (earned, oid))
    if row["user_id"] and earned > 0:
        cur.execute("UPDATE users SET bonus_balance = bonus_balance + ? WHERE user_id = ?", (earned, row["user_id"]))
    conn.commit()
    conn.close()

    await call.answer(f"Выдан ✅ (+{earned} бонусов)")
    try:
        await call.message.edit_reply_markup(reply_markup=None)
        await call.message.reply(f"✅ Заказ #{oid} выдан (начислено +{earned} бонусов).")
    except Exception:
        pass
    if row["user_id"]:
        try:
            await bot.send_message(
                row["user_id"],
                f"🎉 <b>Заказ #{oid} выдан!</b>\n"
                f"🎁 Начислен кэшбэк: <b>+{earned} бонусов</b> (1 бонус = 1 ₽).\n\n"
                "Будем рады твоему отзыву в разделе <b>Профиль → Мои заказы</b> ⭐",
                reply_markup=shop_keyboard(),
            )
        except Exception:
            pass


@router.callback_query(F.data.startswith("order_cancel:"))
async def cb_order_cancel(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        return
    oid = int(call.data.split(":")[1])
    conn = get_db()
    cur = conn.cursor()
    cur.execute("BEGIN IMMEDIATE")
    row = cur.execute("SELECT user_id, status, items_json, bonus_used FROM orders WHERE id = ?", (oid,)).fetchone()
    if not row or row["status"] in ("completed", "cancelled"):
        conn.rollback()
        conn.close()
        await call.answer("Нельзя отменить этот заказ")
        return

    for it in json.loads(row["items_json"]):
        vid, qty = int(it.get("variant_id") or 0), int(it.get("qty") or 0)
        if vid > 0 and qty > 0:
            cur.execute("UPDATE variants SET stock = stock + ? WHERE id = ?", (qty, vid))
    if row["user_id"] and row["bonus_used"] > 0:
        cur.execute("UPDATE users SET bonus_balance = bonus_balance + ? WHERE user_id = ?", (row["bonus_used"], row["user_id"]))

    cur.execute("UPDATE orders SET status = 'cancelled' WHERE id = ?", (oid,))
    conn.commit()
    conn.close()

    await call.answer("Заказ отменён, остатки и бонусы возвращены ↩️")
    try:
        await call.message.edit_reply_markup(reply_markup=None)
        await call.message.reply(f"❌ Заказ #{oid} отменён (остатки и бонусы возвращены).")
    except Exception:
        pass
    if row["user_id"]:
        try:
            await bot.send_message(
                row["user_id"],
                f"❌ <b>Заказ #{oid} был отменён.</b>\nСписанные бонусы возвращены на баланс.",
                reply_markup=shop_keyboard(),
            )
        except Exception:
            pass


@router.callback_query(F.data.startswith("del_review:"))
async def cb_del_review(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        return
    rid = int(call.data.split(":")[1])
    conn = get_db()
    conn.execute("DELETE FROM reviews WHERE id = ?", (rid,))
    conn.commit()
    conn.close()
    await call.answer("Отзыв удалён 🗑")
    try:
        await call.message.edit_text(f"🗑 Отзыв #{rid} удалён.")
    except Exception:
        pass


# === [ANCHOR: 10_WEB_MIDDLEWARE_AND_STATIC] ===
_rate_buckets: dict[str, list[float]] = defaultdict(list)


@web.middleware
async def rate_limit_middleware(request: web.Request, handler):
    if request.path.startswith("/api/"):
        ip = request.headers.get("X-Real-IP") or request.remote or "unknown"
        is_write = request.method in ("POST", "PUT", "DELETE")
        bucket_key = f"{ip}:{'w' if is_write else 'r'}"
        limit = RATE_LIMIT_MAX_WRITE if is_write else RATE_LIMIT_MAX_API
        now_ts = time.monotonic()

        timestamps = [t for t in _rate_buckets[bucket_key] if now_ts - t < RATE_LIMIT_WINDOW_SEC]
        if len(timestamps) >= limit:
            return web.json_response({"ok": False, "error": "Слишком много запросов, подождите минуту"}, status=429)
        timestamps.append(now_ts)
        _rate_buckets[bucket_key] = timestamps
    return await handler(request)


async def handle_static_file(request: web.Request):
    filename = request.match_info.get("filename", "index.html") or "index.html"
    if filename not in {"index.html", "style.css", "app.js"}:
        return web.Response(status=404, text="Not found")
    path = BASE_DIR / filename
    if not path.exists():
        return web.Response(status=404, text="File missing")
    return web.FileResponse(path, headers={"Cache-Control": "no-store, no-cache, must-revalidate"})


async def handle_image(request: web.Request):
    name = request.match_info["name"]
    found = find_image_file(name)
    if found:
        return web.FileResponse(found, headers={"Cache-Control": "public, max-age=3600"})
    return web.Response(text=svg_placeholder(name), content_type="image/svg+xml")


# === [ANCHOR: 11_WEB_API] ===
async def api_health(request: web.Request):
    return web.json_response({"ok": True, "time": now_local().strftime("%Y-%m-%d %H:%M:%S")})


async def api_products(request: web.Request):
    conn = get_db()
    rows = conn.execute("SELECT * FROM products WHERE is_active = 1 ORDER BY sort_order ASC, id ASC").fetchall()

    result = []
    cat_counts = {c["key"]: 0 for c in CATEGORY_META}
    for p in rows:
        variants = conn.execute(
            "SELECT id, name, stock, image FROM variants WHERE product_id = ? ORDER BY id ASC", (p["id"],)
        ).fetchall()
        rev = conn.execute(
            "SELECT COUNT(*) AS cnt, COALESCE(AVG(rating), 0) AS avg_r FROM reviews WHERE product_id = ?", (p["id"],)
        ).fetchone()
        imgs = json.loads(p["images_json"]) if p["images_json"] else [p["image"], f"{p['image']}1"]
        if len(imgs) < 2:
            imgs = [p["image"], f"{p['image']}1"]

        if p["category"] in cat_counts:
            cat_counts[p["category"]] += 1

        result.append({
            "id": p["id"],
            "category": p["category"],
            "brand": p["brand"],
            "name": p["name"],
            "price": p["price"],
            "badge": p["badge"],
            "strength": p["strength"],
            "specs": p["specs"],
            "video_url": p["video_url"],
            "image": imgs[0],
            "images": imgs,
            "views": p["views_count"],
            "total_stock": sum(v["stock"] for v in variants),
            "rating_avg": round(rev["avg_r"], 1) if rev["cnt"] else 0,
            "reviews_count": rev["cnt"],
            "variants": [{"id": v["id"], "name": v["name"], "stock": v["stock"], "image": v["image"] or ""} for v in variants],
        })
    conn.close()

    categories = [{**c, "count": cat_counts.get(c["key"], 0)} for c in CATEGORY_META]
    return web.json_response({
        "products": result,
        "categories": categories,
        "promos": PROMO_BANNERS,
        "manager": MANAGER_USERNAME,
        "bonus_cashback_percent": BONUS_CASHBACK_PERCENT,
        "bonus_max_pay_percent": BONUS_MAX_PAY_PERCENT,
    })


async def api_similar_products(request: web.Request):
    pid = int(request.match_info["product_id"])
    conn = get_db()
    row = conn.execute("SELECT category FROM products WHERE id = ?", (pid,)).fetchone()
    if not row:
        conn.close()
        return web.json_response({"products": []})
    similar = conn.execute(
        "SELECT id, name, price, image, badge FROM products WHERE category = ? AND id != ? AND is_active = 1 ORDER BY views_count DESC LIMIT 4",
        (row["category"], pid),
    ).fetchall()
    conn.close()
    return web.json_response({"products": [dict(r) for r in similar]})


async def api_age_verify(request: web.Request):
    try:
        data = await request.json()
    except Exception:
        return web.json_response({"ok": False}, status=400)
    uid = int(data.get("user_id") or 0)
    if uid > 0:
        upsert_user(
            uid,
            str(data.get("username") or ""),
            str(data.get("first_name") or ""),
            age_verified=True,
        )
    return web.json_response({"ok": True, "age_verified": True})


async def api_track_visit(request: web.Request):
    try:
        data = await request.json()
    except Exception:
        data = {}
    uid = int(data.get("user_id") or 0)
    age_flag = data.get("age_verified")
    if uid > 0:
        upsert_user(
            uid,
            str(data.get("username") or ""),
            str(data.get("first_name") or ""),
            age_verified=True if age_flag else None,
        )
    now = now_local()
    conn = get_db()
    conn.execute(
        "INSERT INTO visits (user_id, visit_date, created_at) VALUES (?, ?, ?)",
        (uid, now.strftime("%Y-%m-%d"), now.strftime("%Y-%m-%d %H:%M:%S")),
    )
    user_row = conn.execute("SELECT age_verified, bonus_balance FROM users WHERE user_id = ?", (uid,)).fetchone() if uid else None
    conn.commit()
    conn.close()
    return web.json_response({
        "ok": True,
        "age_verified": bool(user_row["age_verified"]) if user_row else False,
        "bonus_balance": user_row["bonus_balance"] if user_row else 0,
    })


async def api_track_view(request: web.Request):
    try:
        data = await request.json()
        pid = int(data.get("product_id") or 0)
        uid = int(data.get("user_id") or 0)
        if pid > 0:
            conn = get_db()
            conn.execute("UPDATE products SET views_count = views_count + 1 WHERE id = ?", (pid,))
            conn.execute(
                "INSERT INTO product_views (product_id, user_id, view_date) VALUES (?, ?, ?)",
                (pid, uid, now_local().strftime("%Y-%m-%d")),
            )
            conn.commit()
            conn.close()
    except Exception:
        pass
    return web.json_response({"ok": True})


async def api_favorites(request: web.Request):
    if request.method == "GET":
        uid = int(request.query.get("user_id") or 0)
        if not uid:
            return web.json_response({"favorites": []})
        conn = get_db()
        ids = [r[0] for r in conn.execute("SELECT product_id FROM favorites WHERE user_id = ?", (uid,)).fetchall()]
        conn.close()
        return web.json_response({"favorites": ids})

    try:
        data = await request.json()
    except Exception:
        return web.json_response({"ok": False}, status=400)
    uid = int(data.get("user_id") or 0)
    pid = int(data.get("product_id") or 0)
    action = str(data.get("action") or "toggle").strip().lower()
    if uid <= 0 or pid <= 0:
        return web.json_response({"ok": False, "error": "Некорректные параметры"}, status=400)

    conn = get_db()
    exists = conn.execute("SELECT 1 FROM favorites WHERE user_id = ? AND product_id = ?", (uid, pid)).fetchone()
    if action == "remove" or (action == "toggle" and exists):
        conn.execute("DELETE FROM favorites WHERE user_id = ? AND product_id = ?", (uid, pid))
        is_fav = False
    else:
        conn.execute(
            "INSERT OR IGNORE INTO favorites (user_id, product_id, created_at) VALUES (?, ?, ?)",
            (uid, pid, now_local().strftime("%Y-%m-%d %H:%M:%S")),
        )
        is_fav = True
    ids = [r[0] for r in conn.execute("SELECT product_id FROM favorites WHERE user_id = ?", (uid,)).fetchall()]
    conn.commit()
    conn.close()
    return web.json_response({"ok": True, "is_favorite": is_fav, "favorites": ids})


async def api_check_promo(request: web.Request):
    try:
        data = await request.json()
    except Exception:
        return web.json_response({"ok": False, "error": "Некорректные данные"}, status=400)
    code = str(data.get("code") or "")
    subtotal = max(0, int(data.get("subtotal") or 0))
    conn = get_db()
    ok, discount, msg = evaluate_promo(conn, code, subtotal)
    conn.close()
    return web.json_response({"ok": ok, "discount": discount, "message": msg})


async def api_create_order(request: web.Request):
    try:
        data = await request.json()
    except Exception:
        return web.json_response({"ok": False, "error": "Некорректные данные"}, status=400)

    user_obj = data.get("user") or {}
    uid = int(data.get("user_id") or user_obj.get("id") or 0)
    username = str(data.get("username") or user_obj.get("username") or "").strip()[:64]
    customer_name = str(data.get("customer_name") or user_obj.get("first_name") or "Покупатель").strip()[:80]

    items = data.get("items") or data.get("cart") or []
    district = str(data.get("district") or "").strip()[:80]
    pickup_point = str(data.get("pickup_point") or data.get("landmark") or "Не указана").strip()[:160]
    delivery_date = str(data.get("delivery_date") or "Сегодня").strip()[:40]
    time_slot = str(data.get("time_slot") or data.get("meeting_time") or "В ближайшее время").strip()[:80]
    payment_method = str(data.get("payment_method") or "Наличные").strip()[:60]
    promo_code_in = str(data.get("promo_code") or "").strip().upper()[:32]
    use_bonus_req = max(0, int(data.get("use_bonus") or 0))
    comment = str(data.get("comment") or "").strip()[:400]

    if not items or len(items) > 40:
        return web.json_response({"ok": False, "error": "Корзина пуста или некорректна"}, status=400)

    if uid > 0:
        upsert_user(uid, username, customer_name)

    conn = get_db()
    cur = conn.cursor()
    validated_items, subtotal, raw_profit = [], 0, 0

    try:
        cur.execute("BEGIN IMMEDIATE")
        for it in items:
            vid = int(it.get("variant_id") or 0)
            pid_fb = int(it.get("product_id") or it.get("id") or 0)
            vname_fb = str(it.get("variant") or it.get("variant_name") or "").strip()
            qty = max(1, min(50, int(it.get("qty") or 1)))

            if vid > 0:
                row = cur.execute(
                    """
                    SELECT v.id AS vid, v.name AS vname, v.stock, p.id AS pid, p.name AS pname, p.price, p.buy_price
                    FROM variants v JOIN products p ON p.id = v.product_id WHERE v.id = ?
                    """,
                    (vid,),
                ).fetchone()
            else:
                row = cur.execute(
                    """
                    SELECT v.id AS vid, v.name AS vname, v.stock, p.id AS pid, p.name AS pname, p.price, p.buy_price
                    FROM variants v JOIN products p ON p.id = v.product_id WHERE p.id = ? AND v.name = ?
                    """,
                    (pid_fb, vname_fb),
                ).fetchone()

            if not row or row["stock"] < qty:
                conn.rollback()
                conn.close()
                err = f"Недостаточно в наличии: {row['pname']} ({row['vname']}) — ост. {row['stock']} шт." if row else "Товар не найден"
                return web.json_response({"ok": False, "error": err}, status=400)

            cur.execute("UPDATE variants SET stock = stock - ? WHERE id = ?", (qty, row["vid"]))
            subtotal += row["price"] * qty
            raw_profit += (row["price"] - row["buy_price"]) * qty
            validated_items.append({
                "product_id": row["pid"], "variant_id": row["vid"],
                "product_name": row["pname"], "variant_name": row["vname"],
                "price": row["price"], "qty": qty,
            })

        # Применение промокода
        discount_amount = 0
        applied_promo = ""
        if promo_code_in:
            ok_p, disc_p, _ = evaluate_promo(conn, promo_code_in, subtotal)
            if ok_p and disc_p > 0:
                discount_amount = disc_p
                applied_promo = promo_code_in
                cur.execute("UPDATE promo_codes SET used_count = used_count + 1 WHERE code = ?", (applied_promo,))

        after_promo = max(0, subtotal - discount_amount)

        # Списание бонусов (до BONUS_MAX_PAY_PERCENT от суммы)
        bonus_used = 0
        if uid > 0 and use_bonus_req > 0 and after_promo > 0:
            urow = cur.execute("SELECT bonus_balance FROM users WHERE user_id = ?", (uid,)).fetchone()
            avail_bonus = urow["bonus_balance"] if urow else 0
            max_allowed = int(after_promo * BONUS_MAX_PAY_PERCENT / 100)
            bonus_used = min(use_bonus_req, avail_bonus, max_allowed)
            if bonus_used > 0:
                cur.execute("UPDATE users SET bonus_balance = bonus_balance - ? WHERE user_id = ?", (bonus_used, uid))

        total_price = max(0, after_promo - bonus_used)
        total_profit = raw_profit - discount_amount - bonus_used

        now_str = now_local().strftime("%Y-%m-%d %H:%M:%S")
        cur.execute(
            """
            INSERT INTO orders (
                user_id, username, customer_name, items_json, total_price, total_profit,
                district, pickup_point, delivery_date, time_slot, payment_method,
                promo_code, discount_amount, bonus_used, bonus_earned, comment, status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, 'new', ?)
            """,
            (
                uid, username, customer_name, json.dumps(validated_items, ensure_ascii=False),
                total_price, total_profit, district, pickup_point, delivery_date, time_slot,
                payment_method, applied_promo, discount_amount, bonus_used, comment, now_str,
            ),
        )
        oid = cur.lastrowid
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.exception("Ошибка оформления заказа: %s", e)
        conn.close()
        return web.json_response({"ok": False, "error": "Внутренняя ошибка сервера"}, status=500)
    finally:
        if conn:
            conn.close()

    items_text = "\n".join(f"• <b>{i['product_name']}</b> ({i['variant_name']}) × {i['qty']} = {i['price'] * i['qty']} ₽" for i in validated_items)
    user_link = f"@{username}" if username else f"<a href='tg://user?id={uid}'>{customer_name}</a>"
    extras = ""
    if applied_promo:
        extras += f"🎟 <b>Промокод:</b> {applied_promo} (-{discount_amount} ₽)\n"
    if bonus_used:
        extras += f"🎁 <b>Бонусами:</b> -{bonus_used} ₽\n"

    admin_msg = (
        f"🛒 <b>НОВЫЙ ЗАКАЗ #{oid}</b>\n\n"
        f"👤 <b>Клиент:</b> {customer_name} ({user_link})\n"
        f"📍 <b>Точка:</b> {pickup_point}\n"
        f"⏰ <b>Время:</b> {delivery_date}, {time_slot}\n"
        f"💳 <b>Оплата:</b> {payment_method}\n"
        f"{extras}"
        + (f"💬 <b>Комментарий:</b> {comment}\n" if comment else "")
        + f"\n📦 <b>Состав:</b>\n{items_text}\n\n"
        f"💵 <b>Итого:</b> {total_price} ₽\n"
        f"📈 <b>Чистая маржа:</b> +{total_profit} ₽"
    )
    try:
        await bot.send_message(ADMIN_ID, admin_msg, reply_markup=order_admin_keyboard(oid, "new"))
    except Exception as e:
        logger.error("Ошибка уведомления админу: %s", e)

    if uid:
        try:
            await bot.send_message(
                uid,
                f"✅ <b>Заказ #{oid} принят!</b>\n\n"
                f"📍 Точка: <b>{pickup_point}</b>\n"
                f"⏰ Время: <b>{delivery_date}, {time_slot}</b>\n"
                f"💳 Оплата: <b>{payment_method}</b>\n"
                f"{extras}"
                f"💵 К оплате: <b>{total_price} ₽</b>\n\n"
                "Скоро свяжемся с тобой для подтверждения встречи!",
            )
        except Exception:
            pass

    return web.json_response({
        "ok": True, "order_id": oid, "total_price": total_price,
        "discount_amount": discount_amount, "bonus_used": bonus_used,
    })


def _fetch_user_profile(uid: int) -> dict:
    if not uid:
        return {
            "user_id": 0, "orders": [], "orders_count": 0, "total_spent": 0,
            "rank": "Гость", "next_rank_left": 3000, "bonus_balance": 0,
            "age_verified": False, "favorites": [], "recent_products": [],
        }

    conn = get_db()
    rows = conn.execute("SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC LIMIT 30", (uid,)).fetchall()
    u = conn.execute("SELECT preferred_point, age_verified, bonus_balance FROM users WHERE user_id = ?", (uid,)).fetchone()
    fav_ids = [r[0] for r in conn.execute("SELECT product_id FROM favorites WHERE user_id = ?", (uid,)).fetchall()]
    recent_ids = [
        r[0] for r in conn.execute(
            "SELECT DISTINCT product_id FROM product_views WHERE user_id = ? ORDER BY id DESC LIMIT 6", (uid,)
        ).fetchall()
    ]
    conn.close()

    total_spent = sum((r["total_price"] or 0) for r in rows if r["status"] != "cancelled")
    rank, next_left = calc_user_rank(total_spent)
    orders = [{
        "id": r["id"], "items": json.loads(r["items_json"]), "total_price": r["total_price"],
        "district": r["district"], "pickup_point": r["pickup_point"],
        "delivery_date": r["delivery_date"], "time_slot": r["time_slot"],
        "payment_method": r["payment_method"], "promo_code": r["promo_code"],
        "discount_amount": r["discount_amount"], "bonus_used": r["bonus_used"],
        "bonus_earned": r["bonus_earned"], "comment": r["comment"],
        "status": r["status"], "created_at": r["created_at"],
    } for r in rows]

    return {
        "user_id": uid,
        "orders": orders,
        "orders_count": len(orders),
        "total_spent": total_spent,
        "rank": rank,
        "next_rank_left": next_left,
        "bonus_balance": u["bonus_balance"] if u else 0,
        "age_verified": bool(u["age_verified"]) if u else False,
        "preferred_point": u["preferred_point"] if u else "teatr_chtz",
        "favorites": fav_ids,
        "recent_products": recent_ids,
    }


async def api_get_orders(request: web.Request):
    uid = int(request.query.get("user_id") or 0)
    return web.json_response(_fetch_user_profile(uid))


async def api_get_user(request: web.Request):
    uid = int(request.match_info["user_id"])
    return web.json_response(_fetch_user_profile(uid))


async def api_get_reviews(request: web.Request):
    pid = request.query.get("product_id")
    conn = get_db()
    if pid and pid.isdigit():
        rows = conn.execute("SELECT * FROM reviews WHERE product_id = ? ORDER BY id DESC LIMIT 50", (int(pid),)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM reviews ORDER BY id DESC LIMIT 80").fetchall()
    stat = conn.execute("SELECT COUNT(*) AS cnt, COALESCE(AVG(rating), 0) AS avg_r FROM reviews").fetchone()
    conn.close()
    return web.json_response({
        "avg_rating": round(stat["avg_r"], 1) if stat["cnt"] else 5.0,
        "total_count": stat["cnt"],
        "reviews": [dict(r) for r in rows],
    })


async def api_create_review(request: web.Request):
    try:
        data = await request.json()
    except Exception:
        return web.json_response({"ok": False, "error": "Некорректные данные"}, status=400)

    text = str(data.get("text") or "").strip()[:600]
    if len(text) < 2:
        return web.json_response({"ok": False, "error": "Напишите текст отзыва"}, status=400)

    order_id = int(data.get("order_id") or 0)
    uid = int(data.get("user_id") or 0)
    author = str(data.get("author_name") or data.get("author") or "Покупатель").strip()[:40]
    pid = int(data.get("product_id") or 0)
    pname = str(data.get("product_name") or "Магазин KOSMOS SHOP").strip()[:100]
    vname = str(data.get("variant_name") or "").strip()[:100]
    rating = max(1, min(5, int(data.get("rating") or 5)))

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO reviews (order_id, user_id, author_name, product_id, product_name, variant_name, rating, text, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (order_id, uid, author, pid, pname, vname, rating, text, now_local().strftime("%d.%m.%Y")),
    )
    rid = cur.lastrowid
    conn.commit()
    conn.close()

    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🗑 Удалить отзыв", callback_data=f"del_review:{rid}")]])
    try:
        await bot.send_message(
            ADMIN_ID,
            f"⭐ <b>Новый отзыв #{rid}</b>\n👤 {author}\n📦 {pname}" + (f" • {vname}" if vname else "") + f"\n{'⭐'*rating} ({rating}/5)\n\n💬 {text}",
            reply_markup=kb,
        )
    except Exception:
        pass
    return web.json_response({"ok": True, "review_id": rid})


# === [ANCHOR: 12_SERVER_AND_MAIN] ===
async def daily_report_loop():
    """Раз в сутки в DAILY_REPORT_HOUR (22:00 по Челябинску) делает бэкап БД и шлёт сводку + низкий остаток."""
    last_sent_date = None
    while True:
        try:
            now = now_local()
            today_str = now.strftime("%Y-%m-%d")
            if now.hour == DAILY_REPORT_HOUR and now.minute < 5 and last_sent_date != today_str:
                last_sent_date = today_str
                create_hot_backup()
                await bot.send_message(ADMIN_ID, f"🌙 <b>Вечерняя сводка дня</b>\n\n{build_stats_text(today_str)}")
        except Exception as e:
            logger.error("Ошибка daily_report_loop: %s", e)
        await asyncio.sleep(60)


async def start_web_server():
    app = web.Application(middlewares=[rate_limit_middleware])
    app.router.add_get("/", handle_static_file)
    app.router.add_get("/{filename:(index\\.html|style\\.css|app\\.js)}", handle_static_file)
    app.router.add_get("/images/{name:.+}", handle_image)

    app.router.add_get("/api/health", api_health)
    app.router.add_get("/api/products", api_products)
    app.router.add_get("/api/products/{product_id:\\d+}/similar", api_similar_products)
    app.router.add_post("/api/age-verify", api_age_verify)
    app.router.add_post("/api/track/visit", api_track_visit)
    app.router.add_post("/api/track/view", api_track_view)
    app.router.add_get("/api/favorites", api_favorites)
    app.router.add_post("/api/favorites", api_favorites)
    app.router.add_post("/api/promo/check", api_check_promo)
    app.router.add_post("/api/orders", api_create_order)
    app.router.add_get("/api/orders", api_get_orders)
    app.router.add_get("/api/user/{user_id:\\d+}", api_get_user)
    app.router.add_get("/api/reviews", api_get_reviews)
    app.router.add_post("/api/reviews", api_create_review)

    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", PORT).start()
    logger.info("Веб-сервер запущен на порту %d", PORT)
    return runner


async def main():
    init_db()
    runner = await start_web_server()
    report_task = asyncio.create_task(daily_report_loop())
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        report_task.cancel()
        await runner.cleanup()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())