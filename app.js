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
let managerUsername = "KOSMOS1_SH0P1_BOT";
let currentCategory = "all";
let onlyFavorites = false;
let searchQuery = "";
let favorites = new Set(JSON.parse(localStorage.getItem("kosmos_favs") || "[]"));
let cart = JSON.parse(localStorage.getItem("kosmos_cart") || "[]");
let selectedPointId = localStorage.getItem("kosmos_point") || "teatr_chtz";
let mapInstance = null;
let mapMarkersLayer = null;
let activeDistrict = "all";
let reviewRating = 5;
let activeReviewOrder = null;

// ================= ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ =================
function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => el.classList.add("hidden"), 2300);
}

function formatPrice(n) {
  return `${Number(n || 0).toLocaleString("ru-RU")} ₽`;
}

function saveCart() {
  localStorage.setItem("kosmos_cart", JSON.stringify(cart));
  updateBadges();
}

function saveFavs() {
  localStorage.setItem("kosmos_favs", JSON.stringify([...favorites]));
  updateBadges();
}

function updateBadges() {
  const cartCount = cart.reduce((s, i) => s + i.qty, 0);
  const cartBadge = document.getElementById("cartNavBadge");
  cartBadge.textContent = cartCount;
  cartBadge.classList.toggle("hidden", cartCount === 0);

  const favBadge = document.getElementById("favCountBadge");
  favBadge.textContent = favorites.size;
  favBadge.classList.toggle("hidden", favorites.size === 0);
}

function openModal(id) {
  document.getElementById(id).classList.remove("hidden");
}

function closeModal(id) {
  document.getElementById(id).classList.add("hidden");
}

// ================= ЗАГРУЗКА ДАННЫХ =================
async function trackVisit() {
  try {
    await fetch("/api/track/visit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: tgUser.id || 0,
        username: tgUser.username || "",
        first_name: tgUser.first_name || "",
      }),
    });
  } catch (e) {}
}

async function trackProductView(productId) {
  try {
    await fetch("/api/track/view", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ product_id: productId, user_id: tgUser.id || 0 }),
    });
  } catch (e) {}
}

async function loadProducts() {
  const res = await fetch("/api/products");
  const data = await res.json();
  products = data.products || [];
  if (data.manager) managerUsername = data.manager;
  renderProducts();
}

// ================= КАТАЛОГ (ВАРИАНТ 2: ПЛОТНЫЙ МАРКЕТПЛЕЙС) =================
function renderProducts() {
  const grid = document.getElementById("productsGrid");
  const q = searchQuery.trim().toLowerCase();

  const filtered = products.filter((p) => {
    if (onlyFavorites && !favorites.has(p.id)) return false;
    if (currentCategory !== "all" && p.category !== currentCategory) return false;
    if (q) {
      const inName = p.name.toLowerCase().includes(q);
      const inVars = p.variants.some((v) => v.name.toLowerCase().includes(q));
      if (!inName && !inVars) return false;
    }
    return true;
  });

  document.getElementById("catalogTitle").textContent = onlyFavorites
    ? "Избранное ❤️"
    : "Каталог 🔥";
  document.getElementById("catalogCount").textContent = `${filtered.length} поз.`;

  if (!filtered.length) {
    grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1">Ничего не найдено</div>`;
    return;
  }

  grid.innerHTML = filtered
    .map((p) => {
      const availVars = p.variants.filter((v) => v.stock > 0);
      const isOut = p.total_stock <= 0 || availVars.length === 0;
      const isFav = favorites.has(p.id);
      const badgeClass = p.badge.includes("Новинка") ? "card-badge new" : "card-badge";
      const badgeHtml = p.badge ? `<span class="${badgeClass}">${p.badge}</span>` : "";
      const ratingHtml = p.reviews_count
        ? `<div class="card-rating-mini">★ ${p.rating_avg} (${p.reviews_count})</div>`
        : "";
      const optionsHtml = isOut
        ? `<option value="">Нет в наличии</option>`
        : availVars
            .map((v) => `<option value="${v.id}">${v.name}${v.stock > 1 ? ` (${v.stock})` : ""}</option>`)
            .join("");

      return `
        <article class="product-card" data-pid="${p.id}">
          <div class="card-img-box" onclick="openProductModal(${p.id})">
            ${badgeHtml}
            <button class="card-fav-btn ${isFav ? "active" : ""}" onclick="event.stopPropagation(); toggleFavorite(${p.id})" aria-label="Избранное">
              <svg viewBox="0 0 24 24" width="14" height="14" fill="${isFav ? "currentColor" : "none"}" stroke="currentColor" stroke-width="2.2">
                <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>
              </svg>
            </button>
            <img src="/images/${encodeURIComponent(p.image)}" alt="${p.name}" loading="lazy" />
          </div>
          <div class="card-body">
            <div class="card-price-row">
              <span class="card-price">${formatPrice(p.price)}</span>
              <span class="card-stock ${isOut ? "out" : ""}">
                ${isOut ? "Нет" : `${p.total_stock} шт. в наличии`}
              </span>
            </div>
            <div class="card-title" onclick="openProductModal(${p.id})">${p.name}</div>
            ${ratingHtml}
            <div class="card-controls">
              <select class="variant-select" id="sel-${p.id}" ${isOut ? "disabled" : ""}>
                ${optionsHtml}
              </select>
              <button class="add-square-btn" ${isOut ? "disabled" : ""} onclick="addFromCard(${p.id})">+</button>
            </div>
          </div>
        </article>
      `;
    })
    .join("");
}

window.toggleFavorite = function (pid) {
  if (favorites.has(pid)) {
    favorites.delete(pid);
    showToast("Убрано из избранного");
  } else {
    favorites.add(pid);
    showToast("Добавлено в избранное ❤️");
  }
  saveFavs();
  renderProducts();
};

function addToCart(product, variantId) {
  const variant = product.variants.find((v) => v.id === Number(variantId));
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

// ================= МОДАЛКА ТОВАРА =================
window.openProductModal = async function (pid) {
  const p = products.find((x) => x.id === pid);
  if (!p) return;
  trackProductView(pid);

  const availVars = p.variants.filter((v) => v.stock > 0);
  const isOut = availVars.length === 0;

  document.getElementById("prodModalImg").src = `/images/${encodeURIComponent(p.image)}`;
  document.getElementById("prodModalPrice").textContent = formatPrice(p.price);
  document.getElementById("prodModalStock").textContent = isOut
    ? "Нет в наличии"
    : `${p.total_stock} шт. в наличии`;
  document.getElementById("prodModalName").textContent = p.name;

  const sel = document.getElementById("prodModalSelect");
  sel.innerHTML = isOut
    ? `<option value="">Нет в наличии</option>`
    : availVars.map((v) => `<option value="${v.id}">${v.name} (${v.stock} шт.)</option>`).join("");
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

  try {
    const res = await fetch(`/api/reviews?product_id=${pid}`);
    const data = await res.json();
    if (!data.reviews.length) {
      revList.innerHTML = `<p class="muted-text">Пока нет отзывов на этот товар.</p>`;
    } else {
      revList.innerHTML = data.reviews.map(renderReviewCardHtml).join("");
    }
  } catch (e) {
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
    L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
      maxZoom: 18,
      attribution: "&copy; OSM &copy; CARTO",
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

  // Линии доставки (Братьев Кашириных и Гагарина)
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
      html: `<div class="pin-wrap"><span class="pin-dot"></span><span>${pt.name}</span></div>`,
      iconSize: [0, 0],
    });
    const marker = L.marker([pt.lat, pt.lon], { icon }).addTo(mapMarkersLayer);
    marker.on("click", () => openPointModal(pt));
    bounds.push([pt.lat, pt.lon]);
  });

  if (bounds.length > 0 && mapInstance) {
    mapInstance.fitBounds(bounds, { padding: [36, 36], maxZoom: 14 });
  }

  // Список точек под картой
  const listEl = document.getElementById("mapPointsList");
  listEl.innerHTML = filtered
    .map(
      (pt) => `
      <div class="point-list-card" onclick="openPointModalById('${pt.id}')">
        <div>
          <h4>${pt.name}</h4>
          <p>${pt.districtName} • ${pt.landmark}</p>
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
    localStorage.setItem("kosmos_point", pt.id);
    populatePickupSelect();
    closeModal("pointModal");
    showToast(`Выбрана точка: ${pt.name}`);
    if (cart.length > 0) switchView("cart");
  };

  openModal("pointModal");
}

// ================= КОРЗИНА =================
function populatePickupSelect() {
  const sel = document.getElementById("pickupSelect");
  sel.innerHTML = PICKUP_POINTS.map(
    (pt) =>
      `<option value="${pt.id}" ${pt.id === selectedPointId ? "selected" : ""}>${pt.districtName}: ${pt.name}${pt.minOrder ? ` (от ${pt.minOrder} ₽)` : ""}</option>`
  ).join("");
  updatePickupNotice();
}

function updatePickupNotice() {
  const pt = PICKUP_POINTS.find((x) => x.id === selectedPointId) || PICKUP_POINTS[0];
  const total = cart.reduce((s, i) => s + i.price * i.qty, 0);
  const notice = document.getElementById("pickupNotice");
  const btn = document.getElementById("submitOrderBtn");

  if (pt.minOrder && total < pt.minOrder) {
    notice.className = "pickup-notice warn";
    notice.textContent = `⚠️ Для точки «${pt.name}» бесплатная доставка от ${pt.minOrder} ₽ (добавь ещё на ${pt.minOrder - total} ₽ или выбери другую точку).`;
    btn.disabled = true;
  } else {
    notice.className = "pickup-notice";
    notice.textContent = `✓ ${pt.conditions}`;
    btn.disabled = false;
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
    return;
  }

  clearBtn.classList.remove("hidden");
  checkoutBox.classList.remove("hidden");

  wrap.innerHTML = cart
    .map(
      (item, idx) => `
      <div class="cart-item">
        <img src="/images/${encodeURIComponent(item.image)}" alt="${item.product_name}" />
        <div class="cart-item-info">
          <div class="cart-item-title">${item.product_name}</div>
          <div class="cart-item-var">${item.variant_name}</div>
          <div class="cart-item-price">${formatPrice(item.price * item.qty)}</div>
        </div>
        <div class="qty-box">
          <button class="qty-btn" onclick="changeCartQty(${idx}, -1)">−</button>
          <span>${item.qty}</span>
          <button class="qty-btn" onclick="changeCartQty(${idx}, 1)">+</button>
        </div>
      </div>
    `
    )
    .join("");

  const total = cart.reduce((s, i) => s + i.price * i.qty, 0);
  document.getElementById("cartTotalPrice").textContent = formatPrice(total);
  populatePickupSelect();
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
};

async function submitOrder() {
  if (!cart.length) return;
  const pt = PICKUP_POINTS.find((x) => x.id === selectedPointId) || PICKUP_POINTS[0];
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
        pickup_point: `${pt.districtName} — ${pt.name}`,
        comment: document.getElementById("orderComment").value.trim(),
        items: cart.map((c) => ({ variant_id: c.variant_id, qty: c.qty })),
      }),
    });
    const data = await res.json();
    if (!data.ok) {
      showToast(data.error || "Ошибка заказа");
      btn.disabled = false;
      btn.textContent = "Оформить заказ";
      return;
    }

    cart = [];
    saveCart();
    document.getElementById("orderComment").value = "";
    showToast(`Заказ #${data.order_id} оформлен! 🎉`);
    await loadProducts();
    switchView("profile");
  } catch (e) {
    showToast("Ошибка соединения с сервером");
  } finally {
    btn.disabled = false;
    btn.textContent = "Оформить заказ";
  }
}

// ================= ОТЗЫВЫ =================
function renderReviewCardHtml(r) {
  const stars = "★".repeat(r.rating) + "☆".repeat(5 - r.rating);
  const tag = r.variant_name ? `${r.product_name} • ${r.variant_name}` : r.product_name;
  return `
    <div class="review-card">
      <div class="review-top">
        <span class="review-author">${r.author_name}</span>
        <span class="review-stars">${stars}</span>
      </div>
      <div class="review-product-tag">${tag}</div>
      <div class="review-text">${r.text}</div>
      <div class="muted-text" style="margin-top:6px">${r.created_at}</div>
    </div>
  `;
}

async function loadReviews() {
  const listEl = document.getElementById("reviewsList");
  listEl.innerHTML = `<div class="empty-state">Загрузка отзывов...</div>`;
  try {
    const res = await fetch("/api/reviews");
    const data = await res.json();
    document.getElementById("avgRatingValue").textContent = data.total_count ? data.avg_rating : "5.0";
    document.getElementById("totalReviewsLabel").textContent = `${data.total_count} отзывов`;
    if (!data.reviews.length) {
      listEl.innerHTML = `<div class="empty-state">Отзывов пока нет — стань первым после заказа!</div>`;
    } else {
      listEl.innerHTML = data.reviews.map(renderReviewCardHtml).join("");
    }
  } catch (e) {
    listEl.innerHTML = `<div class="empty-state">Ошибка загрузки отзывов</div>`;
  }
}

// ================= ПРОФИЛЬ И МОИ ЗАКАЗЫ =================
async function loadProfileOrders() {
  const name = tgUser.first_name || "Покупатель";
  document.getElementById("profileName").textContent = name;
  document.getElementById("profileAvatar").textContent = name.charAt(0).toUpperCase();
  document.getElementById("profileUsername").textContent = tgUser.username
    ? `@${tgUser.username}`
    : `ID: ${tgUser.id || "гость"}`;

  const listEl = document.getElementById("ordersList");
  if (!tgUser.id) {
    listEl.innerHTML = `<div class="empty-state">Открой магазин через Telegram-бота, чтобы видеть историю заказов и оставлять отзывы.</div>`;
    return;
  }

  listEl.innerHTML = `<div class="empty-state">Загрузка заказов...</div>`;
  try {
    const res = await fetch(`/api/orders?user_id=${tgUser.id}`);
    const data = await res.json();
    window._myOrders = data.orders || [];
    if (!window._myOrders.length) {
      listEl.innerHTML = `<div class="empty-state">У тебя пока нет заказов.</div>`;
      return;
    }

    listEl.innerHTML = window._myOrders
      .map(
        (ord) => `
        <div class="order-card">
          <div class="order-head">
            <span>Заказ #${ord.id}</span>
            <span>${formatPrice(ord.total_price)}</span>
          </div>
          <div class="muted-text" style="margin-bottom:6px">📍 ${ord.pickup_point} • ${ord.created_at}</div>
          <div class="order-items-mini">
            ${ord.items.map((i) => `• ${i.product_name} (${i.variant_name}) × ${i.qty}`).join("<br/>")}
          </div>
          <div class="order-actions">
            <button class="order-btn review" onclick="openReviewModal(${ord.id})">⭐ Оставить отзыв</button>
            <button class="order-btn repeat" onclick="repeatOrder(${ord.id})">🔄 Повторить заказ</button>
          </div>
        </div>
      `
      )
      .join("");
  } catch (e) {
    listEl.innerHTML = `<div class="empty-state">Не удалось загрузить заказы</div>`;
  }
}

window.repeatOrder = function (orderId) {
  const ord = (window._myOrders || []).find((o) => o.id === orderId);
  if (!ord) return;
  let added = 0;
  ord.items.forEach((it) => {
    const prod = products.find((p) => p.id === it.product_id);
    if (!prod) return;
    const v = prod.variants.find((x) => x.id === it.variant_id && x.stock > 0);
    if (v) {
      addToCart(prod, v.id);
      added++;
    }
  });
  if (added > 0) {
    switchView("cart");
  } else {
    showToast("Товары из этого заказа уже закончились");
  }
};

window.openReviewModal = function (orderId) {
  const ord = (window._myOrders || []).find((o) => o.id === orderId);
  if (!ord) return;
  activeReviewOrder = ord;
  const sel = document.getElementById("revItemSelect");
  sel.innerHTML = ord.items
    .map(
      (it, idx) =>
        `<option value="${idx}">${it.product_name} — ${it.variant_name}</option>`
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
    if (data.ok) {
      closeModal("reviewModal");
      showToast("Спасибо за отзыв! ⭐");
      await loadProducts();
      switchView("reviews");
    } else {
      showToast(data.error || "Ошибка отправки");
    }
  } catch (e) {
    showToast("Ошибка сети");
  } finally {
    btn.disabled = false;
  }
}

// ================= НАВИГАЦИЯ И СОБЫТИЯ =================
function switchView(name) {
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  document.getElementById(`view-${name}`).classList.add("active");
  document.querySelectorAll(".nav-item").forEach((b) => {
    b.classList.toggle("active", b.dataset.view === name);
  });

  if (name === "map") initMapIfNeeded();
  if (name === "cart") renderCart();
  if (name === "reviews") loadReviews();
  if (name === "profile") loadProfileOrders();
}

document.addEventListener("DOMContentLoaded", () => {
  updateBadges();
  trackVisit();
  loadProducts();

  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.view));
  });

  document.querySelectorAll("#categoryTabs .cat-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#categoryTabs .cat-pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      currentCategory = btn.dataset.cat;
      renderProducts();
    });
  });

  document.querySelectorAll("#districtPills .cat-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#districtPills .cat-pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeDistrict = btn.dataset.district;
      renderMapPoints();
    });
  });

  document.getElementById("searchInput").addEventListener("input", (e) => {
    searchQuery = e.target.value;
    renderProducts();
  });

  document.getElementById("favToggleBtn").addEventListener("click", (e) => {
    onlyFavorites = !onlyFavorites;
    e.currentTarget.classList.toggle("active", onlyFavorites);
    switchView("home");
    renderProducts();
  });

  document.getElementById("pickupSelect").addEventListener("change", (e) => {
    selectedPointId = e.target.value;
    localStorage.setItem("kosmos_point", selectedPointId);
    updatePickupNotice();
  });

  document.getElementById("openMapFromCartBtn").addEventListener("click", () => switchView("map"));
  document.getElementById("clearCartBtn").addEventListener("click", () => {
    cart = [];
    saveCart();
    renderCart();
  });
  document.getElementById("submitOrderBtn").addEventListener("click", submitOrder);

  document.querySelectorAll("#starPicker .star-btn").forEach((btn) => {
    btn.addEventListener("click", () => setStarRating(Number(btn.dataset.star)));
  });
  document.getElementById("submitReviewBtn").addEventListener("click", submitReview);

  document.querySelectorAll("[data-close]").forEach((el) => {
    el.addEventListener("click", () => closeModal(el.dataset.close));
  });
});