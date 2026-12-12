const tg = window.Telegram?.WebApp;
if (tg) {
  tg.ready();
  tg.expand();
}

const tgUser = tg?.initDataUnsafe?.user || {
  id: 0,
  first_name: "Гость",
  username: "",
};

// ================= ТОЧКИ ВСТРЕЧИ ЧЕЛЯБИНСК =================
const PICKUP_POINTS = [
  // ЧТЗ
  {
    id: "teatr_chtz",
    district: "chtz",
    districtName: "ЧТЗ",
    name: "Театр ЧТЗ",
    lat: 55.1612,
    lon: 61.4488,
    landmark: "Главный вход / остановка «Театр ЧТЗ» (просп. Ленина)",
    transport: "Трамваи № 5, 18, 22; автобусы № 4, 18, 123 (и др. — посмотреть на картах)",
    conditions: "Бесплатно • Самовывоз в любое время, по договорённости",
    minOrder: 0,
  },
  {
    id: "sad_pobedy",
    district: "chtz",
    districtName: "ЧТЗ",
    name: "Сад Победы",
    lat: 55.1714,
    lon: 61.4545,
    landmark: "Вход у Додо Пиццы (со стороны ул. Героев Танкограда / Салютной)",
    transport: "Маршрутки № 19, 32, 78; автобусы № 1, 4, 34; троллейбус № 19 (и др. — посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  {
    id: "gorki",
    district: "chtz",
    districtName: "ЧТЗ",
    name: "ТРК Горки",
    lat: 55.1647,
    lon: 61.4259,
    landmark: "Главный вход со стороны ул. Артиллерийской / ост. «ТРК Горки»",
    transport: "Трамваи; автобусы № 2, 4, 9; троллейбусы № 10, 19 (и др. — посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  {
    id: "strela",
    district: "chtz",
    districtName: "ЧТЗ",
    name: "Стрела",
    lat: 55.1825,
    lon: 61.4272,
    landmark: "Перекрёсток ул. Горького и просп. Победы / ост. «Стрела»",
    transport: "Трамваи; маршрутка № 19; автобус № 8 (и др. — посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  // ЧУРИЛОВО
  {
    id: "davydova",
    district: "churilovo",
    districtName: "Чурилово",
    name: "Ост. Виктора Давыдова",
    lat: 55.1818,
    lon: 61.5315,
    landmark: "Остановка «Виктора Давыдова» (рядом Детская библиотека № 19 / ул. Трашутина)",
    transport: "Автобусы № 2, 34, 43 (и др. — посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  // ЦЕНТР И ТЕПЛОТЕХ
  {
    id: "teploteh",
    district: "center",
    districtName: "Центр / Теплотех",
    name: "Теплотех",
    lat: 55.1835,
    lon: 61.3982,
    landmark: "Встреча у Бургер Кинга (перекрёсток просп. Победы и ул. Кирова)",
    transport: "Трамваи, троллейбусы, автобусы (посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  {
    id: "cirk",
    district: "center",
    districtName: "Центр / Теплотех",
    name: "Цирк",
    lat: 55.1723,
    lon: 61.4008,
    landmark: "Площадь перед главным входом Челябинского цирка (ул. Кирова)",
    transport: "Трамваи № 3, 14, 16, 22; автобусы № 8, 18, 71 (и др. — посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  {
    id: "kirovka",
    district: "center",
    districtName: "Центр / Теплотех",
    name: "Кировка",
    lat: 55.1604,
    lon: 61.4026,
    landmark: "Пересечение Кировки и просп. Ленина (ост. «Площадь Революции» / «Алое поле»)",
    transport: "Троллейбусы № 10, 12, 19; автобусы (посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  {
    id: "megapolis",
    district: "center",
    districtName: "Центр / Теплотех",
    name: "КРК Мегаполис",
    lat: 55.1682,
    lon: 61.3917,
    landmark: "Центральный вход со стороны Свердловского проспекта",
    transport: "Автобусы № 15, 18, 35, 51; троллейбус № 12 (и др. — посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  {
    id: "trk_ural",
    district: "center",
    districtName: "Центр / Теплотех",
    name: "ТРК Урал",
    lat: 55.1565,
    lon: 61.3960,
    landmark: "Главный вход со стороны ул. Воровского / ост. «ТРК Урал»",
    transport: "Автобусы № 2, 14, 51, 64; троллейбус № 12 (и др. — посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  {
    id: "kurchatov",
    district: "center",
    districtName: "Центр / Теплотех",
    name: "Пам. Курчатова",
    lat: 55.1592,
    lon: 61.3672,
    landmark: "Площадка у памятника / ост. «ЮУрГУ» (просп. Ленина)",
    transport: "Автобусы № 4, 15, 18, 64, 123; троллейбусы № 10, 19 (и др. — посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  // СЕВЕРО-ЗАПАД (ОТ 800 ₽)
  {
    id: "fokus",
    district: "sz",
    districtName: "Северо-Запад",
    name: "ТРК Фокус",
    lat: 55.1972,
    lon: 61.3125,
    landmark: "Вход со стороны ул. Молдавской / Комсомольского просп.",
    transport: "Автобусы № 18, 31; троллейбусы № 12, 14, 17 (и др. — посмотреть на картах)",
    conditions: "Бесплатно от 800 ₽ • Встреча по договорённости, писать заранее, доставка от 30 мин",
    minOrder: 800,
  },
  {
    id: "kosmos",
    district: "sz",
    districtName: "Северо-Запад",
    name: "ТК Космос",
    lat: 55.1886,
    lon: 61.3005,
    landmark: "Вход со стороны ул. Чичерина / просп. Победы",
    transport: "Трамваи; автобусы № 9, 31, 34, 64 (и др. — посмотреть на картах)",
    conditions: "Бесплатно от 800 ₽ • Встреча по договорённости, писать заранее, доставка от 30 мин",
    minOrder: 800,
  },
  {
    id: "topolinka",
    district: "sz",
    districtName: "Северо-Запад",
    name: "Тополинка",
    lat: 55.1645,
    lon: 61.2980,
    landmark: "Тополиная аллея (ул. Университетская Набережная / ул. Академика Королёва)",
    transport: "Автобусы № 18, 51, 64, 71 (и др. — посмотреть на картах)",
    conditions: "Бесплатно от 800 ₽ • Встреча по договорённости, писать заранее, доставка от 30 мин",
    minOrder: 800,
  },
  {
    id: "rodnik",
    district: "sz",
    districtName: "Северо-Запад",
    name: "ТРК Родник",
    lat: 55.1714,
    lon: 61.3621,
    landmark: "Главный вход со стороны ул. Труда / ул. Северо-Крымской",
    transport: "Автобусы № 8, 9, 15, 18, 71 (и др. — посмотреть на картах)",
    conditions: "Бесплатно от 800 ₽ • Встреча по договорённости, писать заранее, доставка от 30 мин",
    minOrder: 800,
  },
  {
    id: "kashirinyh_line",
    district: "sz",
    districtName: "Северо-Запад",
    name: "Вдоль ул. Братьев Кашириных",
    lat: 55.1814,
    lon: 61.3360,
    landmark: "От ул. Чичерина / Лукойл до Магнит Экстра и Родника (укажи дом в комментарии)",
    transport: "Встреча по линии ул. Братьев Кашириных",
    conditions: "Бесплатно от 800 ₽ • Доставка по договорённости от 30 мин",
    minOrder: 800,
  },
  // ЛЕНИНСКИЙ
  {
    id: "almaz",
    district: "leninsky",
    districtName: "Ленинский",
    name: "ТРЦ Алмаз",
    lat: 55.1342,
    lon: 61.4480,
    landmark: "Главный вход со стороны Копейского шоссе / ост. «ТРЦ Алмаз»",
    transport: "Автобус № 123; маршрутки № 19, 32; троллейбус № 10 (и др. — посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  {
    id: "avrora",
    district: "leninsky",
    districtName: "Ленинский",
    name: "Аврора",
    lat: 55.1180,
    lon: 61.4305,
    landmark: "Перекрёсток ул. Гагарина и ул. Дзержинского / ост. «Аврора»",
    transport: "Маршрутки № 19, 32; троллейбус № 10 (и др. — посмотреть на картах)",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
  {
    id: "gagarina_line",
    district: "leninsky",
    districtName: "Ленинский",
    name: "Вдоль ул. Гагарина",
    lat: 55.1285,
    lon: 61.4360,
    landmark: "От автодороги Меридиан / Квартал КБС до Авроры (укажи дом в комментарии)",
    transport: "Встреча по линии ул. Гагарина",
    conditions: "Бесплатно • Встреча по договорённости, писать заранее",
    minOrder: 0,
  },
];

const DELIVERY_LINES = [
  {
    pointId: "kashirinyh_line",
    coords: [
      [55.1745, 61.3075],
      [55.1815, 61.3205],
      [55.1815, 61.3470],
      [55.1810, 61.3620],
      [55.1714, 61.3621],
    ],
  },
  {
    pointId: "gagarina_line",
    coords: [
      [55.1392, 61.4408],
      [55.1285, 61.4358],
      [55.1180, 61.4305],
    ],
  },
];

// ================= СОСТОЯНИЕ =================
let products = [];
let categories = [];
let promos = [];
let managerUsername = "KOSMOS1_SH0P1_BOT";
let bonusCashbackPercent = 5;
let bonusMaxPayPercent = 30;

let userProfile = {
  user_id: tgUser.id || 0,
  orders: [],
  orders_count: 0,
  total_spent: 0,
  rank: "Гость",
  next_rank_left: 3000,
  bonus_balance: 0,
  age_verified: localStorage.getItem("kosmos_age_verified") === "1",
  preferred_point: "teatr_chtz",
  favorites: [],
  recent_products: [],
};

let currentCategory = "all";
let onlyFavorites = false;
let onlyInStock = false;
let sortMode = "default";
let searchQuery = "";

let favorites = new Set(JSON.parse(localStorage.getItem("kosmos_favs") || "[]"));
let cart = JSON.parse(localStorage.getItem("kosmos_cart") || "[]");

let selectedPointId = localStorage.getItem("kosmos_point") || "teatr_chtz";
let selectedDistrict =
  PICKUP_POINTS.find((pt) => pt.id === selectedPointId)?.district || "chtz";
let selectedDeliveryDate = "Сегодня";
let selectedTimeSlot = "В ближайшее время";
let selectedPaymentMethod = "Наличные";

let appliedPromoCode = "";
let promoDiscount = 0;
let useBonuses = false;

let mapInstance = null;
let mapMarkersLayer = null;
let activeDistrict = "all";
let reviewRating = 5;
let activeReviewOrder = null;
let galleryScrollHandler = null;

// ================= ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ =================
function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function showToast(msg) {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => el.classList.add("hidden"), 2500);
}

function formatPrice(n) {
  return `${Number(n || 0).toLocaleString("ru-RU")} ₽`;
}

function saveCart() {
  localStorage.setItem("kosmos_cart", JSON.stringify(cart));
  updateBadges();
}

function saveFavsLocal() {
  localStorage.setItem("kosmos_favs", JSON.stringify([...favorites]));
  updateBadges();
}

function updateBadges() {
  const cartCount = cart.reduce((sum, item) => sum + item.qty, 0);
  const cartBadge = document.getElementById("cartNavBadge");
  if (cartBadge) {
    cartBadge.textContent = String(cartCount);
    cartBadge.classList.toggle("hidden", cartCount === 0);
  }

  const favBadge = document.getElementById("favCountBadge");
  if (favBadge) {
    favBadge.textContent = String(favorites.size);
    favBadge.classList.toggle("hidden", favorites.size === 0);
  }
}

function openModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove("hidden");
}

function closeModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.add("hidden");
}

function getUniqueDistricts() {
  const seen = new Map();
  PICKUP_POINTS.forEach((pt) => {
    if (!seen.has(pt.district)) {
      seen.set(pt.district, pt.districtName);
    }
  });
  return [...seen.entries()].map(([key, name]) => ({ key, name }));
}

function getStatusMeta(status) {
  switch (status) {
    case "shipped":
      return { cls: "status-shipped", label: "🚗 В пути" };
    case "completed":
      return { cls: "status-completed", label: "✅ Выдан" };
    case "cancelled":
      return { cls: "status-cancelled", label: "❌ Отменён" };
    default:
      return { cls: "status-new", label: "🟡 Новый" };
  }
}

function getRankClass(rank) {
  if (rank === "VIP") return "rank-vip";
  if (rank === "Свой") return "rank-own";
  return "rank-guest";
}

// ================= API-ВЫЗОВЫ И ЗАГРУЗКА ДАННЫХ =================
async function trackVisit(ageVerified = false) {
  try {
    const res = await fetch("/api/track/visit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: tgUser.id || 0,
        username: tgUser.username || "",
        first_name: tgUser.first_name || "",
        age_verified: Boolean(ageVerified),
      }),
    });
    if (!res.ok) return;
    const data = await res.json();
    if (typeof data.bonus_balance === "number") {
      userProfile.bonus_balance = data.bonus_balance;
    }
    if (data.age_verified) {
      userProfile.age_verified = true;
      localStorage.setItem("kosmos_age_verified", "1");
    }
  } catch (err) {
    console.error("trackVisit error:", err);
  }
}

async function trackProductView(productId) {
  try {
    await fetch("/api/track/view", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        product_id: productId,
        user_id: tgUser.id || 0,
      }),
    });
  } catch (err) {
    console.error("trackProductView error:", err);
  }
}

async function syncFavoritesFromServer() {
  const uid = tgUser.id || 0;
  if (!uid) return;
  try {
    const res = await fetch(`/api/favorites?user_id=${uid}`);
    if (!res.ok) return;
    const data = await res.json();
    if (Array.isArray(data.favorites)) {
      favorites = new Set(data.favorites.map(Number));
      saveFavsLocal();
    }
  } catch (err) {
    console.error("syncFavoritesFromServer error:", err);
  }
}

async function loadProducts() {
  try {
    const res = await fetch("/api/products");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    products = data.products || [];
    categories = data.categories || [];
    promos = data.promos || [];
    if (data.manager) managerUsername = String(data.manager).trim();
    if (typeof data.bonus_cashback_percent === "number") {
      bonusCashbackPercent = data.bonus_cashback_percent;
    }
    if (typeof data.bonus_max_pay_percent === "number") {
      bonusMaxPayPercent = data.bonus_max_pay_percent;
    }

    renderBanners();
    renderCategoryCards();
    renderCategoryTabs();
    renderProducts();
  } catch (err) {
    console.error("loadProducts error:", err);
    showToast("Не удалось загрузить каталог");
  }
}

async function loadProfile(shouldRender = true) {
  try {
    const uid = tgUser.id || 0;
    const res = await fetch(`/api/orders?user_id=${uid}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();

    const localAgeOk = localStorage.getItem("kosmos_age_verified") === "1";
    userProfile = {
      ...userProfile,
      ...data,
      age_verified: Boolean(data.age_verified) || localAgeOk,
      orders: data.orders || [],
      favorites: data.favorites || [],
      recent_products: data.recent_products || [],
    };

    if (uid > 0 && Array.isArray(data.favorites)) {
      favorites = new Set(data.favorites.map(Number));
      saveFavsLocal();
    }

    if (data.preferred_point && !localStorage.getItem("kosmos_point")) {
      const pt = PICKUP_POINTS.find((x) => x.id === data.preferred_point);
      if (pt) {
        selectedPointId = pt.id;
        selectedDistrict = pt.district;
      }
    }

    if (shouldRender) {
      renderProfileView();
    }
    return userProfile;
  } catch (err) {
    console.error("loadProfile error:", err);
    if (shouldRender) {
      renderProfileView();
      showToast("Не удалось загрузить профиль");
    }
    return userProfile;
  }
}

// ================= ПРОВЕРКА ВОЗРАСТА 18+ =================
function checkAgeGate() {
  const modal = document.getElementById("ageModal");
  if (!modal) return;
  if (!userProfile.age_verified) {
    modal.classList.remove("hidden");
  } else {
    modal.classList.add("hidden");
  }
}

async function confirmAge18() {
  const yesBtn = document.getElementById("ageYesBtn");
  if (yesBtn) yesBtn.disabled = true;

  try {
    const res = await fetch("/api/age-verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: tgUser.id || 0,
        username: tgUser.username || "",
        first_name: tgUser.first_name || "",
      }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    userProfile.age_verified = true;
    localStorage.setItem("kosmos_age_verified", "1");
    closeModal("ageModal");
    await trackVisit(true);
    await loadProducts();
  } catch (err) {
    console.error("confirmAge18 error:", err);
    showToast("Ошибка подтверждения возраста");
  } finally {
    if (yesBtn) yesBtn.disabled = false;
  }
}

function rejectAge18() {
  const sheet = document.querySelector("#ageModal .age-sheet");
  if (sheet) {
    sheet.innerHTML = `
      <h2>Доступ ограничен</h2>
      <p>Магазин KOSMOS SHOP предназначен только для совершеннолетних (18+).</p>
      <div class="age-buttons" style="grid-template-columns:1fr;">
        <button class="age-no" type="button" id="ageCloseWebAppBtn">Закрыть</button>
      </div>
    `;
    const closeBtn = document.getElementById("ageCloseWebAppBtn");
    if (closeBtn) {
      closeBtn.addEventListener("click", () => {
        if (tg?.close) tg.close();
      });
    }
  }
  if (tg?.close) {
    setTimeout(() => tg.close(), 1200);
  }
}

// ================= ГЛАВНАЯ: БАННЕРЫ, КАТЕГОРИИ, КАТАЛОГ =================
function renderBanners() {
  const wrap = document.getElementById("bannersScroll");
  if (!wrap) return;
  if (!promos.length) {
    wrap.classList.add("hidden");
    return;
  }
  wrap.classList.remove("hidden");

  wrap.innerHTML = promos
    .map((promo) => {
      const sub =
        promo.subtitle ||
        (promo.key === "promo_delivery"
          ? "19 точек встречи по Челябинску"
          : `Кэшбэк ${bonusCashbackPercent}% с каждого заказа`);
      return `
        <div class="banner-card" data-promo-key="${escapeHtml(promo.key)}">
          <img src="/images/${encodeURIComponent(promo.cover)}.webp" alt="${escapeHtml(promo.title)}" loading="lazy" />
          <div class="banner-overlay">
            <div class="banner-title">${escapeHtml(promo.title)}</div>
            <div class="banner-sub">${escapeHtml(sub)}</div>
          </div>
        </div>
      `;
    })
    .join("");

  wrap.querySelectorAll(".banner-card").forEach((card) => {
    card.addEventListener("click", () => {
      const key = card.dataset.promoKey;
      if (key === "promo_delivery") {
        switchView("map");
      } else {
        selectCategory("all", true);
      }
    });
  });
}

function renderCategoryCards() {
  const grid = document.getElementById("catCardsGrid");
  if (!grid) return;
  if (!categories.length) {
    grid.classList.add("hidden");
    return;
  }
  grid.classList.remove("hidden");

  grid.innerHTML = categories
    .map(
      (cat) => `
      <button class="cat-card" type="button" data-cat-card="${escapeHtml(cat.key)}">
        <img src="/images/${encodeURIComponent(cat.cover)}" alt="${escapeHtml(cat.title)}" loading="lazy" />
        <div class="cat-card-info">
          <div class="cat-card-title">${escapeHtml(cat.title)}</div>
          <div class="cat-card-count">${cat.count} поз.</div>
        </div>
      </button>
    `
    )
    .join("");

  grid.querySelectorAll(".cat-card").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectCategory(btn.dataset.catCard, true);
    });
  });
}

function renderCategoryTabs() {
  const tabsWrap = document.getElementById("categoryTabs");
  if (!tabsWrap) return;

  const tabs = [
    { key: "all", title: "Все", count: products.length },
    ...categories.map((cat) => ({
      key: cat.key,
      title: cat.title,
      count: cat.count,
    })),
  ];

  tabsWrap.innerHTML = tabs
    .map(
      (tab) => `
      <button class="cat-pill ${currentCategory === tab.key ? "active" : ""}" type="button" data-cat="${escapeHtml(tab.key)}">
        ${escapeHtml(tab.title)}<span class="cat-count">${tab.count}</span>
      </button>
    `
    )
    .join("");

  tabsWrap.querySelectorAll(".cat-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectCategory(btn.dataset.cat, false);
    });
  });
}

function selectCategory(catKey, scrollToGrid) {
  currentCategory = catKey || "all";
  onlyFavorites = false;
  const favBtn = document.getElementById("favToggleBtn");
  if (favBtn) favBtn.classList.remove("active");

  document.querySelectorAll("#categoryTabs .cat-pill").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.cat === currentCategory);
  });

  renderProducts();

  if (scrollToGrid) {
    const titleEl = document.getElementById("catalogTitle");
    if (titleEl) {
      titleEl.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }
}

function renderProducts() {
  const grid = document.getElementById("productsGrid");
  if (!grid) return;

  const q = searchQuery.trim().toLowerCase();

  let filtered = products.filter((p) => {
    if (onlyFavorites && !favorites.has(p.id)) return false;
    if (currentCategory !== "all" && p.category !== currentCategory) return false;
    if (onlyInStock && p.total_stock <= 0) return false;
    if (q) {
      const inName = p.name.toLowerCase().includes(q);
      const inBrand = (p.brand || "").toLowerCase().includes(q);
      const inVars = (p.variants || []).some((v) => v.name.toLowerCase().includes(q));
      if (!inName && !inBrand && !inVars) return false;
    }
    return true;
  });

  if (sortMode === "price_asc") {
    filtered = [...filtered].sort((a, b) => a.price - b.price);
  } else if (sortMode === "price_desc") {
    filtered = [...filtered].sort((a, b) => b.price - a.price);
  } else if (sortMode === "popular") {
    filtered = [...filtered].sort((a, b) => (b.views || 0) - (a.views || 0));
  } else if (sortMode === "new") {
    filtered = [...filtered].sort((a, b) => {
      const aNew = (a.badge || "").includes("Новинка") ? 1 : 0;
      const bNew = (b.badge || "").includes("Новинка") ? 1 : 0;
      if (bNew !== aNew) return bNew - aNew;
      return b.id - a.id;
    });
  }

  const activeCatObj = categories.find((c) => c.key === currentCategory);
  document.getElementById("catalogTitle").textContent = onlyFavorites
    ? "Избранное ❤️"
    : currentCategory !== "all" && activeCatObj
    ? activeCatObj.title
    : "Каталог 🔥";
  document.getElementById("catalogCount").textContent = `${filtered.length} поз.`;

  if (!filtered.length) {
    grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1">Ничего не найдено</div>`;
    return;
  }

  grid.innerHTML = filtered
    .map((p) => {
      const availVars = (p.variants || []).filter((v) => v.stock > 0);
      const isOut = p.total_stock <= 0 || availVars.length === 0;
      const isFav = favorites.has(p.id);
      const badgeClass = (p.badge || "").includes("Новинка") ? "card-badge new" : "card-badge";
      const badgeHtml = p.badge ? `<span class="${badgeClass}">${escapeHtml(p.badge)}</span>` : "";
      const brandHtml = p.brand ? `<div class="product-brand">${escapeHtml(p.brand)}</div>` : "";
      const ratingHtml = p.reviews_count
        ? `<div class="card-rating-mini">★ ${p.rating_avg} (${p.reviews_count})</div>`
        : "";
      const optionsHtml = isOut
        ? `<option value="">Нет в наличии</option>`
        : availVars
            .map(
              (v) =>
                `<option value="${v.id}">${escapeHtml(v.name)}${v.stock > 1 ? ` (${v.stock})` : ""}</option>`
            )
            .join("");

      return `
        <article class="product-card" data-pid="${p.id}">
          <div class="card-img-box" onclick="openProductModal(${p.id})">
            ${badgeHtml}
            <button class="card-fav-btn ${isFav ? "active" : ""}" type="button" onclick="event.stopPropagation(); toggleFavorite(${p.id})" aria-label="Избранное">
              <svg viewBox="0 0 24 24" width="14" height="14" fill="${isFav ? "currentColor" : "none"}" stroke="currentColor" stroke-width="2.2">
                <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>
              </svg>
            </button>
            <img src="/images/${encodeURIComponent(p.image)}" alt="${escapeHtml(p.name)}" loading="lazy" />
          </div>
          <div class="card-body">
            ${brandHtml}
            <div class="card-price-row">
              <span class="card-price">${formatPrice(p.price)}</span>
              <span class="card-stock ${isOut ? "out" : ""}">
                ${isOut ? "Нет" : `${p.total_stock} шт. в наличии`}
              </span>
            </div>
            <div class="card-title" onclick="openProductModal(${p.id})">${escapeHtml(p.name)}</div>
            ${ratingHtml}
            <div class="card-controls">
              <select class="variant-select" id="sel-${p.id}" ${isOut ? "disabled" : ""}>
                ${optionsHtml}
              </select>
              <button class="add-square-btn" type="button" ${isOut ? "disabled" : ""} onclick="addFromCard(${p.id})">+</button>
            </div>
          </div>
        </article>
      `;
    })
    .join("");
}

window.toggleFavorite = async function (pid) {
  const uid = tgUser.id || 0;
  const wasFav = favorites.has(pid);

  if (wasFav) favorites.delete(pid);
  else favorites.add(pid);
  saveFavsLocal();
  renderProducts();

  if (uid > 0) {
    try {
      const res = await fetch("/api/favorites", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: uid,
          product_id: pid,
          action: "toggle",
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (data.ok && Array.isArray(data.favorites)) {
        favorites = new Set(data.favorites.map(Number));
        saveFavsLocal();
        renderProducts();
        showToast(data.is_favorite ? "Добавлено в избранное ❤️" : "Убрано из избранного");
      }
    } catch (err) {
      console.error("toggleFavorite error:", err);
      if (wasFav) favorites.add(pid);
      else favorites.delete(pid);
      saveFavsLocal();
      renderProducts();
      showToast("Ошибка сохранения избранного");
    }
  } else {
    showToast(wasFav ? "Убрано из избранного" : "Добавлено в избранное ❤️");
  }
};

function addToCart(product, variantId) {
  const variant = (product.variants || []).find((v) => v.id === Number(variantId));
  if (!variant || variant.stock <= 0) {
    showToast("Нет в наличии");
    return;
  }
  const existing = cart.find((c) => c.variant_id === variant.id);
  if (existing) {
    if (existing.qty >= variant.stock) {
      showToast(`Максимум в наличии: ${variant.stock} шт.`);
      return;
    }
    existing.qty += 1;
  } else {
    cart.push({
      product_id: product.id,
      variant_id: variant.id,
      product_name: product.name,
      variant_name: variant.name,
      price: product.price,
      image: product.image,
      max_stock: variant.stock,
      qty: 1,
    });
  }
  saveCart();
  showToast(`+1 ${product.name} (${variant.name})`);
}

window.addFromCard = function (pid) {
  const product = products.find((p) => p.id === pid);
  const sel = document.getElementById(`sel-${pid}`);
  if (!product || !sel || !sel.value) return;
  addToCart(product, sel.value);
};

// ================= МОДАЛКА ТОВАРА: ГАЛЕРЕЯ, СПЕКИ, ПОХОЖИЕ =================
function setupProductGallery(images, productName) {
  const track = document.getElementById("galleryTrack");
  const dotsWrap = document.getElementById("galleryDots");
  const counter = document.getElementById("galleryCounter");
  if (!track || !dotsWrap || !counter) return;

  const list = Array.isArray(images) && images.length ? images : ["kosmos"];

  track.innerHTML = list
    .map(
      (img) =>
        `<img src="/images/${encodeURIComponent(img)}" alt="${escapeHtml(productName)}" loading="lazy" />`
    )
    .join("");

  dotsWrap.innerHTML = list
    .map(
      (_, idx) =>
        `<button type="button" class="gallery-dot ${idx === 0 ? "active" : ""}" data-slide="${idx}" aria-label="Фото ${idx + 1}"></button>`
    )
    .join("");
  dotsWrap.classList.toggle("hidden", list.length <= 1);

  counter.textContent = `1/${list.length}`;
  track.scrollLeft = 0;

  if (galleryScrollHandler) {
    track.removeEventListener("scroll", galleryScrollHandler);
  }

  galleryScrollHandler = () => {
    const width = track.clientWidth || 1;
    const activeIdx = Math.min(list.length - 1, Math.max(0, Math.round(track.scrollLeft / width)));
    counter.textContent = `${activeIdx + 1}/${list.length}`;
    dotsWrap.querySelectorAll(".gallery-dot").forEach((dot, i) => {
      dot.classList.toggle("active", i === activeIdx);
    });
  };
  track.addEventListener("scroll", galleryScrollHandler, { passive: true });

  dotsWrap.querySelectorAll(".gallery-dot").forEach((dot) => {
    dot.addEventListener("click", () => {
      const idx = Number(dot.dataset.slide || 0);
      track.scrollTo({ left: idx * (track.clientWidth || 0), behavior: "smooth" });
    });
  });
}

async function loadSimilarProducts(productId) {
  const container = document.getElementById("similarScroll");
  const section = container?.closest(".similar-section");
  if (!container) return;

  container.innerHTML = `<span class="muted-text">Загрузка...</span>`;
  if (section) section.classList.remove("hidden");

  try {
    const res = await fetch(`/api/products/${productId}/similar`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    const list = data.products || [];

    if (!list.length) {
      if (section) section.classList.add("hidden");
      return;
    }

    container.innerHTML = list
      .map(
        (item) => `
        <div class="similar-card" onclick="openProductModal(${item.id})">
          <img src="/images/${encodeURIComponent(item.image)}" alt="${escapeHtml(item.name)}" loading="lazy" />
          <div class="sim-name">${escapeHtml(item.name)}</div>
          <div class="sim-price">${formatPrice(item.price)}</div>
        </div>
      `
      )
      .join("");
  } catch (err) {
    console.error("loadSimilarProducts error:", err);
    if (section) section.classList.add("hidden");
  }
}

window.openProductModal = async function (pid) {
  const p = products.find((x) => x.id === pid);
  if (!p) return;
  trackProductView(pid);

  const availVars = (p.variants || []).filter((v) => v.stock > 0);
  const isOut = availVars.length === 0;

  const imgs = Array.isArray(p.images) && p.images.length ? p.images : [p.image];
  setupProductGallery(imgs, p.name);

  const hiddenImg = document.getElementById("prodModalImg");
  if (hiddenImg) hiddenImg.src = `/images/${encodeURIComponent(p.image)}`;

  const videoBtn = document.getElementById("videoBtn");
  if (videoBtn) {
    if (p.video_url) {
      videoBtn.href = p.video_url;
      videoBtn.classList.remove("hidden");
    } else {
      videoBtn.classList.add("hidden");
    }
  }

  const brandEl = document.getElementById("prodModalBrand");
  if (brandEl) {
    brandEl.textContent = p.brand || "";
    brandEl.classList.toggle("hidden", !p.brand);
  }

  const strengthEl = document.getElementById("prodModalStrength");
  if (strengthEl) {
    strengthEl.textContent = p.strength || "";
    strengthEl.classList.toggle("hidden", !p.strength);
  }

  const specsEl = document.getElementById("prodModalSpecs");
  if (specsEl) {
    specsEl.textContent = p.specs || "";
    specsEl.classList.toggle("hidden", !p.specs);
  }

  document.getElementById("prodModalPrice").textContent = formatPrice(p.price);
  const stockEl = document.getElementById("prodModalStock");
  stockEl.textContent = isOut ? "Нет в наличии" : `${p.total_stock} шт. в наличии`;
  stockEl.classList.toggle("out", isOut);
  document.getElementById("prodModalName").textContent = p.name;

  const sel = document.getElementById("prodModalSelect");
  sel.innerHTML = isOut
    ? `<option value="">Нет в наличии</option>`
    : availVars
        .map((v) => `<option value="${v.id}">${escapeHtml(v.name)} (${v.stock} шт.)</option>`)
        .join("");
  sel.disabled = isOut;

  const addBtn = document.getElementById("prodModalAddBtn");
  addBtn.disabled = isOut;
  addBtn.onclick = () => {
    addToCart(p, sel.value);
    closeModal("productModal");
  };

  const revList = document.getElementById("prodModalReviewsList");
  revList.innerHTML = `<p class="muted-text">Загрузка отзывов...</p>`;

  openModal("productModal");
  loadSimilarProducts(pid);

  try {
    const res = await fetch(`/api/reviews?product_id=${pid}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    if (!data.reviews || !data.reviews.length) {
      revList.innerHTML = `<p class="muted-text">Пока нет отзывов на этот товар.</p>`;
    } else {
      revList.innerHTML = data.reviews.map(renderReviewCardHtml).join("");
    }
  } catch (err) {
    console.error("product reviews error:", err);
    revList.innerHTML = `<p class="muted-text">Не удалось загрузить отзывы.</p>`;
  }
};

// ================= ТЁМНАЯ ИНТЕРАКТИВНАЯ КАРТА =================
function initMapIfNeeded() {
  if (!mapInstance) {
    mapInstance = L.map("mapContainer", {
      center: [55.1644, 61.4025],
      zoom: 12,
      zoomControl: false,
    });
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: "&copy; OpenStreetMap",
    }).addTo(mapInstance);
    mapMarkersLayer = L.layerGroup().addTo(mapInstance);
  }
  setTimeout(() => {
    mapInstance.invalidateSize();
    renderMapPoints();
  }, 80);
}

function renderMapPoints() {
  if (!mapMarkersLayer) return;
  mapMarkersLayer.clearLayers();

  const filtered = PICKUP_POINTS.filter(
    (pt) => activeDistrict === "all" || pt.district === activeDistrict
  );

  DELIVERY_LINES.forEach((line) => {
    const pt = PICKUP_POINTS.find((x) => x.id === line.pointId);
    if (!pt) return;
    if (activeDistrict !== "all" && pt.district !== activeDistrict) return;
    const poly = L.polyline(line.coords, {
      color: "#a855f7",
      weight: 5,
      opacity: 0.85,
      dashArray: "8, 6",
    }).addTo(mapMarkersLayer);
    poly.on("click", () => openPointModal(pt));
  });

  const bounds = [];
  filtered.forEach((pt) => {
    const icon = L.divIcon({
      className: "custom-map-pin",
      html: `<div class="pin-wrap"><span class="pin-dot"></span><span>${escapeHtml(pt.name)}</span></div>`,
      iconSize: [0, 0],
    });
    const marker = L.marker([pt.lat, pt.lon], { icon }).addTo(mapMarkersLayer);
    marker.on("click", () => openPointModal(pt));
    bounds.push([pt.lat, pt.lon]);
  });

  if (bounds.length > 0 && mapInstance) {
    mapInstance.fitBounds(bounds, { padding: [36, 36], maxZoom: 14 });
  }

  const listEl = document.getElementById("mapPointsList");
  listEl.innerHTML = filtered
    .map(
      (pt) => `
      <div class="point-list-card" onclick="openPointModalById('${pt.id}')">
        <div>
          <h4>${escapeHtml(pt.name)}</h4>
          <p>${escapeHtml(pt.districtName)} • ${escapeHtml(pt.landmark)}</p>
        </div>
        <span class="point-min-tag ${pt.minOrder ? "paid" : ""}">
          ${pt.minOrder ? `от ${pt.minOrder} ₽` : "Бесплатно"}
        </span>
      </div>
    `
    )
    .join("");
}

window.openPointModalById = function (id) {
  const pt = PICKUP_POINTS.find((x) => x.id === id);
  if (pt) openPointModal(pt);
};

function openPointModal(pt) {
  document.getElementById("pmDistrict").textContent = pt.districtName;
  document.getElementById("pmTitle").textContent = pt.name;
  document.getElementById("pmLandmark").textContent = pt.landmark;
  document.getElementById("pmTransport").textContent = pt.transport;
  document.getElementById("pmConditions").textContent = pt.conditions;

  document.getElementById("pmYandexLink").href =
    `https://yandex.ru/maps/?pt=${pt.lon},${pt.lat}&z=17&l=map`;
  document.getElementById("pm2GisLink").href =
    `https://2gis.ru/chelyabinsk/geo/${pt.lon},${pt.lat}`;
  const msgText = encodeURIComponent(`Привет! Хочу забрать заказ на точке: ${pt.name} (${pt.districtName})`);
  document.getElementById("pmManagerLink").href = `https://t.me/${managerUsername}?text=${msgText}`;

  document.getElementById("pmSelectBtn").onclick = () => {
    selectedPointId = pt.id;
    selectedDistrict = pt.district;
    localStorage.setItem("kosmos_point", pt.id);
    populateDistrictAndPickupSelects();
    closeModal("pointModal");
    showToast(`Выбрана точка: ${pt.name}`);
    if (cart.length > 0) switchView("cart");
  };

  openModal("pointModal");
}

// ================= КОРЗИНА, ПРОМОКОДЫ И БОНУСЫ =================
function populateDistrictAndPickupSelects() {
  const distSel = document.getElementById("districtSelect");
  const pickupSel = document.getElementById("pickupSelect");
  if (!distSel || !pickupSel) return;

  const districts = getUniqueDistricts();
  distSel.innerHTML = districts
    .map(
      (d) =>
        `<option value="${escapeHtml(d.key)}" ${d.key === selectedDistrict ? "selected" : ""}>${escapeHtml(d.name)}</option>`
    )
    .join("");

  const ptsInDistrict = PICKUP_POINTS.filter((pt) => pt.district === selectedDistrict);
  if (!ptsInDistrict.some((pt) => pt.id === selectedPointId) && ptsInDistrict.length) {
    selectedPointId = ptsInDistrict[0].id;
    localStorage.setItem("kosmos_point", selectedPointId);
  }

  pickupSel.innerHTML = ptsInDistrict
    .map(
      (pt) =>
        `<option value="${escapeHtml(pt.id)}" ${pt.id === selectedPointId ? "selected" : ""}>${escapeHtml(pt.name)}${pt.minOrder ? ` (от ${pt.minOrder} ₽)` : ""}</option>`
    )
    .join("");

  recalculateCartTotals();
}

function getCartSubtotal() {
  return cart.reduce((sum, item) => sum + item.price * item.qty, 0);
}

function recalculateCartTotals() {
  const subtotal = getCartSubtotal();
  const pt = PICKUP_POINTS.find((x) => x.id === selectedPointId) || PICKUP_POINTS[0];

  const effectivePromo = Math.min(subtotal, promoDiscount);
  const afterPromo = Math.max(0, subtotal - effectivePromo);

  const availBonus = Number(userProfile.bonus_balance || 0);
  const bonusToggleEl = document.getElementById("bonusToggle");
  const bonusAvailText = document.getElementById("bonusAvailText");
  const bonusSwitch = document.getElementById("bonusSwitch");

  const maxBonusPay = Math.floor((afterPromo * bonusMaxPayPercent) / 100);
  const actualBonusUsed = useBonuses && availBonus > 0 ? Math.min(availBonus, maxBonusPay) : 0;

  if (bonusToggleEl) {
    bonusToggleEl.classList.toggle("hidden", availBonus <= 0);
  }
  if (bonusAvailText) {
    bonusAvailText.textContent = `Доступно: ${availBonus} бонусов (до ${maxBonusPay} ₽)`;
  }
  if (bonusSwitch) {
    bonusSwitch.classList.toggle("on", useBonuses && actualBonusUsed > 0);
  }

  const finalTotal = Math.max(0, afterPromo - actualBonusUsed);
  const earnedBonuses = Math.floor((finalTotal * bonusCashbackPercent) / 100);

  const promoLine = document.getElementById("promoDiscountLine");
  const promoVal = document.getElementById("promoDiscountVal");
  if (promoLine && promoVal) {
    promoLine.classList.toggle("hidden", effectivePromo <= 0);
    promoVal.textContent = `-${formatPrice(effectivePromo)}`;
  }

  const bonusLine = document.getElementById("bonusDiscountLine");
  const bonusVal = document.getElementById("bonusDiscountVal");
  if (bonusLine && bonusVal) {
    bonusLine.classList.toggle("hidden", actualBonusUsed <= 0);
    bonusVal.textContent = `-${formatPrice(actualBonusUsed)}`;
  }

  const earnedNotice = document.getElementById("bonusEarnedNotice");
  const earnedVal = document.getElementById("bonusEarnedVal");
  if (earnedNotice && earnedVal) {
    earnedNotice.classList.toggle("hidden", earnedBonuses <= 0);
    earnedVal.textContent = String(earnedBonuses);
  }

  document.getElementById("cartTotalPrice").textContent = formatPrice(finalTotal);

  const notice = document.getElementById("pickupNotice");
  const submitBtn = document.getElementById("submitOrderBtn");
  if (pt.minOrder && subtotal < pt.minOrder) {
    notice.className = "pickup-notice warn";
    notice.textContent = `⚠️ Для точки «${pt.name}» бесплатная доставка от ${pt.minOrder} ₽ (добавь ещё на ${pt.minOrder - subtotal} ₽ или выбери другую точку).`;
    submitBtn.disabled = true;
  } else {
    notice.className = "pickup-notice";
    notice.textContent = `✓ ${pt.conditions}`;
    submitBtn.disabled = false;
  }

  return { subtotal, effectivePromo, actualBonusUsed, finalTotal, earnedBonuses };
}

function resetPromoState() {
  appliedPromoCode = "";
  promoDiscount = 0;
  const input = document.getElementById("promoInput");
  const msg = document.getElementById("promoMsg");
  if (input) {
    input.value = "";
    input.classList.remove("applied");
  }
  if (msg) {
    msg.textContent = "";
    msg.className = "promo-msg hidden";
  }
}

async function applyPromoCode(silent = false) {
  const input = document.getElementById("promoInput");
  const msgEl = document.getElementById("promoMsg");
  const btn = document.getElementById("promoApplyBtn");
  if (!input || !msgEl) return;

  const code = input.value.trim().toUpperCase();
  if (!code) {
    appliedPromoCode = "";
    promoDiscount = 0;
    input.classList.remove("applied");
    msgEl.className = "promo-msg hidden";
    recalculateCartTotals();
    return;
  }

  const subtotal = getCartSubtotal();
  if (btn) btn.disabled = true;

  try {
    const res = await fetch("/api/promo/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code, subtotal }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();

    if (data.ok && data.discount > 0) {
      appliedPromoCode = code;
      promoDiscount = Number(data.discount);
      input.classList.add("applied");
      msgEl.textContent = data.message || `Скидка -${promoDiscount} ₽ применена`;
      msgEl.className = "promo-msg ok";
      if (!silent) showToast(msgEl.textContent);
    } else {
      appliedPromoCode = "";
      promoDiscount = 0;
      input.classList.remove("applied");
      msgEl.textContent = data.message || "Промокод недействителен";
      msgEl.className = "promo-msg err";
      if (!silent) showToast(msgEl.textContent);
    }
    recalculateCartTotals();
  } catch (err) {
    console.error("applyPromoCode error:", err);
    showToast("Ошибка проверки промокода");
  } finally {
    if (btn) btn.disabled = false;
  }
}

function renderCart() {
  const wrap = document.getElementById("cartItemsContainer");
  const checkoutBox = document.getElementById("checkoutBox");
  const clearBtn = document.getElementById("clearCartBtn");

  if (!cart.length) {
    wrap.innerHTML = `<div class="empty-state">Корзина пока пуста.<br/>Выбери товары на главной!</div>`;
    checkoutBox.classList.add("hidden");
    clearBtn.classList.add("hidden");
    resetPromoState();
    useBonuses = false;
    return;
  }

  clearBtn.classList.remove("hidden");
  checkoutBox.classList.remove("hidden");

  wrap.innerHTML = cart
    .map(
      (item, idx) => `
      <div class="cart-item">
        <img src="/images/${encodeURIComponent(item.image)}" alt="${escapeHtml(item.product_name)}" />
        <div class="cart-item-info">
          <div class="cart-item-title">${escapeHtml(item.product_name)}</div>
          <div class="cart-item-var">${escapeHtml(item.variant_name)}</div>
          <div class="cart-item-price">${formatPrice(item.price * item.qty)}</div>
        </div>
        <div class="qty-box">
          <button class="qty-btn" type="button" onclick="changeCartQty(${idx}, -1)">−</button>
          <span>${item.qty}</span>
          <button class="qty-btn" type="button" onclick="changeCartQty(${idx}, 1)">+</button>
        </div>
      </div>
    `
    )
    .join("");

  populateDistrictAndPickupSelects();
}

window.changeCartQty = function (idx, delta) {
  const item = cart[idx];
  if (!item) return;
  const next = item.qty + delta;
  if (next <= 0) {
    cart.splice(idx, 1);
  } else if (next <= (item.max_stock || 99)) {
    item.qty = next;
  } else {
    showToast(`В наличии только ${item.max_stock} шт.`);
  }
  saveCart();
  renderCart();
  if (appliedPromoCode && cart.length > 0) {
    applyPromoCode(true);
  }
};

async function submitOrder() {
  if (!cart.length) return;
  const pt = PICKUP_POINTS.find((x) => x.id === selectedPointId) || PICKUP_POINTS[0];
  const { actualBonusUsed } = recalculateCartTotals();
  const btn = document.getElementById("submitOrderBtn");

  btn.disabled = true;
  btn.textContent = "Отправляем...";

  try {
    const res = await fetch("/api/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: tgUser.id || 0,
        username: tgUser.username || "",
        customer_name: tgUser.first_name || "Покупатель",
        district: pt.districtName,
        pickup_point: `${pt.districtName} — ${pt.name}`,
        delivery_date: selectedDeliveryDate,
        time_slot: selectedTimeSlot,
        payment_method: selectedPaymentMethod,
        promo_code: appliedPromoCode,
        use_bonus: actualBonusUsed,
        comment: document.getElementById("orderComment").value.trim(),
        items: cart.map((c) => ({ variant_id: c.variant_id, qty: c.qty })),
      }),
    });
    const data = await res.json();
    if (!res.ok || !data.ok) {
      showToast(data.error || "Ошибка оформления заказа");
      return;
    }

    cart = [];
    saveCart();
    resetPromoState();
    useBonuses = false;
    document.getElementById("orderComment").value = "";

    showToast(`Заказ #${data.order_id} оформлен! 🎉`);
    await Promise.all([loadProducts(), loadProfile(false)]);
    switchView("profile");
  } catch (err) {
    console.error("submitOrder error:", err);
    showToast("Ошибка соединения с сервером");
  } finally {
    btn.disabled = false;
    btn.textContent = "Оформить заказ";
  }
}

// ================= ОТЗЫВЫ =================
function renderReviewCardHtml(r) {
  const rating = Math.min(5, Math.max(1, Number(r.rating || 5)));
  const stars = "★".repeat(rating) + "☆".repeat(5 - rating);
  const tag = r.variant_name
    ? `${r.product_name} • ${r.variant_name}`
    : r.product_name || "KOSMOS SHOP";
  return `
    <div class="review-card">
      <div class="review-top">
        <span class="review-author">${escapeHtml(r.author_name)}</span>
        <span class="review-stars">${stars}</span>
      </div>
      <div class="review-product-tag">${escapeHtml(tag)}</div>
      <div class="review-text">${escapeHtml(r.text)}</div>
      <div class="muted-text" style="margin-top:6px">${escapeHtml(r.created_at)}</div>
    </div>
  `;
}

async function loadReviews() {
  const listEl = document.getElementById("reviewsList");
  listEl.innerHTML = `<div class="empty-state">Загрузка отзывов...</div>`;
  try {
    const res = await fetch("/api/reviews");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    document.getElementById("avgRatingValue").textContent = data.total_count
      ? data.avg_rating
      : "5.0";
    document.getElementById("totalReviewsLabel").textContent = `${data.total_count} отзывов`;

    if (!data.reviews || !data.reviews.length) {
      listEl.innerHTML = `<div class="empty-state">Отзывов пока нет — стань первым после заказа!</div>`;
    } else {
      listEl.innerHTML = data.reviews.map(renderReviewCardHtml).join("");
    }
  } catch (err) {
    console.error("loadReviews error:", err);
    listEl.innerHTML = `<div class="empty-state">Ошибка загрузки отзывов</div>`;
    showToast("Не удалось загрузить отзывы");
  }
}

// ================= ПРОФИЛЬ И МОИ ЗАКАЗЫ =================
function renderProfileView() {
  const name = tgUser.first_name || "Покупатель";
  document.getElementById("profileName").textContent = name;
  document.getElementById("profileAvatar").textContent = name.charAt(0).toUpperCase();
  document.getElementById("profileUsername").textContent = tgUser.username
    ? `@${tgUser.username}`
    : `ID: ${tgUser.id || "гость"}`;

  const rank = userProfile.rank || "Гость";
  const rankBadge = document.getElementById("rankBadge");
  if (rankBadge) {
    rankBadge.textContent = rank;
    rankBadge.className = `rank-badge ${getRankClass(rank)}`;
  }

  const bonusEl = document.getElementById("bonusBalance");
  if (bonusEl) {
    bonusEl.textContent = String(userProfile.bonus_balance || 0);
  }

  const progressBar = document.getElementById("rankProgressBar");
  const progressText = document.getElementById("rankProgressText");
  const nextLeft = Number(userProfile.next_rank_left || 0);

  if (progressBar && progressText) {
    if (rank === "VIP") {
      progressBar.style.width = "100%";
      progressText.textContent = "Максимальный ранг «VIP» достигнут 👑";
    } else if (rank === "Свой") {
      const pct = Math.min(100, Math.max(0, ((10000 - nextLeft) / 10000) * 100));
      progressBar.style.width = `${pct.toFixed(1)}%`;
      progressText.textContent = `До ранга «VIP» осталось ${formatPrice(nextLeft)}`;
    } else {
      const pct = Math.min(100, Math.max(0, ((3000 - nextLeft) / 3000) * 100));
      progressBar.style.width = `${pct.toFixed(1)}%`;
      progressText.textContent = `До ранга «Свой» осталось ${formatPrice(nextLeft)}`;
    }
  }

  const listEl = document.getElementById("ordersList");
  if (!tgUser.id) {
    listEl.innerHTML = `<div class="empty-state">Открой магазин через Telegram-бота, чтобы видеть историю заказов, бонусы и оставлять отзывы.</div>`;
    return;
  }

  const orders = userProfile.orders || [];
  if (!orders.length) {
    listEl.innerHTML = `<div class="empty-state">У тебя пока нет заказов.</div>`;
    return;
  }

  listEl.innerHTML = orders
    .map((ord) => {
      const st = getStatusMeta(ord.status);
      const details = [
        ord.pickup_point ? `📍 ${ord.pickup_point}` : "",
        ord.delivery_date || ord.time_slot
          ? `⏰ ${[ord.delivery_date, ord.time_slot].filter(Boolean).join(", ")}`
          : "",
        ord.payment_method ? `💳 ${ord.payment_method}` : "",
      ]
        .filter(Boolean)
        .join(" • ");

      const discounts = [];
      if (ord.promo_code && ord.discount_amount) {
        discounts.push(`промо ${ord.promo_code}: -${formatPrice(ord.discount_amount)}`);
      }
      if (ord.bonus_used) {
        discounts.push(`бонусы: -${formatPrice(ord.bonus_used)}`);
      }
      const discountHtml = discounts.length
        ? `<div class="muted-text" style="margin-bottom:4px">🎟 ${escapeHtml(discounts.join(" • "))}</div>`
        : "";
      const earnedHtml = ord.bonus_earned
        ? `<div class="muted-text" style="color:var(--gold);margin-bottom:4px">🎁 Начислено +${ord.bonus_earned} бонусов</div>`
        : "";

      return `
        <div class="order-card">
          <div class="order-head">
            <span>Заказ #${ord.id}</span>
            <span class="status-badge ${st.cls}">${st.label}</span>
          </div>
          <div class="muted-text" style="margin-bottom:4px">${escapeHtml(details)}</div>
          <div class="muted-text" style="margin-bottom:6px">🕒 ${escapeHtml(ord.created_at)} • <b>${formatPrice(ord.total_price)}</b></div>
          ${discountHtml}
          ${earnedHtml}
          <div class="order-items-mini">
            ${(ord.items || [])
              .map(
                (i) =>
                  `• ${escapeHtml(i.product_name)} (${escapeHtml(i.variant_name)}) × ${i.qty}`
              )
              .join("<br/>")}
          </div>
          <div class="order-actions">
            <button class="order-btn review" type="button" onclick="openReviewModal(${ord.id})">⭐ Оставить отзыв</button>
            <button class="order-btn repeat" type="button" onclick="repeatOrder(${ord.id})">🔄 Повторить заказ</button>
          </div>
        </div>
      `;
    })
    .join("");
}

window.repeatOrder = function (orderId) {
  const ord = (userProfile.orders || []).find((o) => o.id === orderId);
  if (!ord) return;
  let added = 0;
  (ord.items || []).forEach((it) => {
    const prod = products.find((p) => p.id === it.product_id);
    if (!prod) return;
    const v = (prod.variants || []).find((x) => x.id === it.variant_id && x.stock > 0);
    if (v) {
      addToCart(prod, v.id);
      added += 1;
    }
  });
  if (added > 0) {
    switchView("cart");
  } else {
    showToast("Товары из этого заказа уже закончились");
  }
};

window.openReviewModal = function (orderId) {
  const ord = (userProfile.orders || []).find((o) => o.id === orderId);
  if (!ord || !ord.items || !ord.items.length) return;
  activeReviewOrder = ord;
  const sel = document.getElementById("revItemSelect");
  sel.innerHTML = ord.items
    .map(
      (it, idx) =>
        `<option value="${idx}">${escapeHtml(it.product_name)} — ${escapeHtml(it.variant_name)}</option>`
    )
    .join("");
  document.getElementById("revText").value = "";
  setStarRating(5);
  openModal("reviewModal");
};

function setStarRating(val) {
  reviewRating = val;
  document.querySelectorAll("#starPicker .star-btn").forEach((btn) => {
    btn.classList.toggle("active", Number(btn.dataset.star) <= val);
  });
}

async function submitReview() {
  if (!activeReviewOrder) return;
  const idx = Number(document.getElementById("revItemSelect").value || 0);
  const item = activeReviewOrder.items[idx];
  const text = document.getElementById("revText").value.trim();
  if (!text) {
    showToast("Напиши пару слов в отзыве");
    return;
  }

  const btn = document.getElementById("submitReviewBtn");
  btn.disabled = true;
  try {
    const res = await fetch("/api/reviews", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        order_id: activeReviewOrder.id,
        user_id: tgUser.id || 0,
        author_name: tgUser.first_name || "Покупатель",
        product_id: item.product_id,
        product_name: item.product_name,
        variant_name: item.variant_name,
        rating: reviewRating,
        text,
      }),
    });
    const data = await res.json();
    if (res.ok && data.ok) {
      closeModal("reviewModal");
      showToast("Спасибо за отзыв! ⭐");
      await loadProducts();
      switchView("reviews");
    } else {
      showToast(data.error || "Ошибка отправки отзыва");
    }
  } catch (err) {
    console.error("submitReview error:", err);
    showToast("Ошибка сети при отправке отзыва");
  } finally {
    btn.disabled = false;
  }
}

// ================= НАВИГАЦИЯ И СОБЫТИЯ =================
function switchView(name) {
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  const target = document.getElementById(`view-${name}`);
  if (target) target.classList.add("active");

  document.querySelectorAll(".nav-item").forEach((b) => {
    b.classList.toggle("active", b.dataset.view === name);
  });

  if (name === "map") initMapIfNeeded();
  if (name === "cart") renderCart();
  if (name === "reviews") loadReviews();
  if (name === "profile") loadProfile(true);
}

function bindPillsGroup(groupId, dataAttr, onSelect) {
  const group = document.getElementById(groupId);
  if (!group) return;
  group.querySelectorAll(".pill").forEach((pill) => {
    pill.addEventListener("click", () => {
      group.querySelectorAll(".pill").forEach((p) => p.classList.remove("active"));
      pill.classList.add("active");
      onSelect(pill.dataset[dataAttr]);
    });
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  updateBadges();

  // Навигация
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.view));
  });

  // Закрытие всех модалок
  document.querySelectorAll("[data-close]").forEach((el) => {
    el.addEventListener("click", () => closeModal(el.dataset.close));
  });

  // 18+ модалка
  const ageYesBtn = document.getElementById("ageYesBtn");
  const ageNoBtn = document.getElementById("ageNoBtn");
  if (ageYesBtn) ageYesBtn.addEventListener("click", confirmAge18);
  if (ageNoBtn) ageNoBtn.addEventListener("click", rejectAge18);

  // Поиск, сортировка, наличие, избранное
  document.getElementById("searchInput").addEventListener("input", (e) => {
    searchQuery = e.target.value;
    renderProducts();
  });

  const sortSelect = document.getElementById("sortSelect");
  if (sortSelect) {
    sortSelect.addEventListener("change", (e) => {
      sortMode = e.target.value;
      renderProducts();
    });
  }

  const inStockToggle = document.getElementById("inStockToggle");
  if (inStockToggle) {
    inStockToggle.addEventListener("click", () => {
      onlyInStock = !onlyInStock;
      inStockToggle.classList.toggle("active", onlyInStock);
      renderProducts();
    });
  }

  document.getElementById("favToggleBtn").addEventListener("click", (e) => {
    onlyFavorites = !onlyFavorites;
    e.currentTarget.classList.toggle("active", onlyFavorites);
    switchView("home");
    renderProducts();
  });

  // Фильтры районов на карте
  document.querySelectorAll("#districtPills .cat-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#districtPills .cat-pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeDistrict = btn.dataset.district;
      renderMapPoints();
    });
  });

  // Корзина: район, точка, pills, промокод, бонусы
  const distSel = document.getElementById("districtSelect");
  if (distSel) {
    distSel.addEventListener("change", (e) => {
      selectedDistrict = e.target.value;
      populateDistrictAndPickupSelects();
    });
  }

  document.getElementById("pickupSelect").addEventListener("change", (e) => {
    selectedPointId = e.target.value;
    localStorage.setItem("kosmos_point", selectedPointId);
    recalculateCartTotals();
  });

  document.getElementById("openMapFromCartBtn").addEventListener("click", () => switchView("map"));

  bindPillsGroup("deliveryDatePills", "date", (val) => {
    selectedDeliveryDate = val || "Сегодня";
  });
  bindPillsGroup("timeSlotPills", "time", (val) => {
    selectedTimeSlot = val || "В ближайшее время";
  });
  bindPillsGroup("paymentPills", "pay", (val) => {
    selectedPaymentMethod = val || "Наличные";
  });

  const promoApplyBtn = document.getElementById("promoApplyBtn");
  if (promoApplyBtn) {
    promoApplyBtn.addEventListener("click", () => applyPromoCode(false));
  }

  const bonusToggle = document.getElementById("bonusToggle");
  if (bonusToggle) {
    bonusToggle.addEventListener("click", () => {
      useBonuses = !useBonuses;
      recalculateCartTotals();
    });
  }

  document.getElementById("clearCartBtn").addEventListener("click", () => {
    cart = [];
    saveCart();
    renderCart();
  });

  document.getElementById("submitOrderBtn").addEventListener("click", submitOrder);

  // Отзывы
  document.querySelectorAll("#starPicker .star-btn").forEach((btn) => {
    btn.addEventListener("click", () => setStarRating(Number(btn.dataset.star)));
  });
  document.getElementById("submitReviewBtn").addEventListener("click", submitReview);

  // Стартовая загрузка профиля, избранного и проверка 18+
  await Promise.all([loadProfile(false), syncFavoritesFromServer()]);
  checkAgeGate();

  if (userProfile.age_verified) {
    await trackVisit(true);
  }
  await loadProducts();
});