// "2026-11-26" reads as 2026年11月26日 in Japanese; other languages keep the plain date.
function checkedDate(day) {
  const parts = /^(\d{4})-(\d{2})-(\d{2})$/.exec(day ?? '');
  return parts && siteLanguage === 'ja' ? `${parts[1]}年${Number(parts[2])}月${Number(parts[3])}日` : day;
}

const diningForm = byId('dining-form');
const diningStation = byId('dining-station');
const locateDining = byId('dining-locate');
const locateNote = byId('dining-locate-note');
const diningStatus = byId('dining-status');
const diningResults = byId('dining-results');
const diningCategory = byId('dining-category');
const streetElement = byId('dining-street');
const streetButton = byId('street-map-button');
const streetReset = byId('street-map-reset');
const streetDrag = byId('street-map-drag');
const streetLegend = byId('street-map-legend');
const streetStatus = byId('street-map-status');
const coarsePointer = window.matchMedia('(pointer: coarse)').matches;
const pinSpacing = 52;
let diningDirectory;
let diningOrigin;
let locationRequest = 0;
let diningLoadFailed = false;
let streetRequested = false;
let streetLibrary;
let streetMap;
let streetMarkers;
let mapSearch;

function mapsUrl(section, params) {
  return 'https://www.google.com/maps/' + section + '/?' + new URLSearchParams({ api: '1', ...params });
}

function diningDistance([latitude, longitude], { lat, lon }) {
  const radians = Math.PI / 180;
  const latitudeTerm = Math.sin((lat - latitude) * radians / 2) ** 2;
  const longitudeTerm = Math.sin((lon - longitude) * radians / 2) ** 2;
  const square = latitudeTerm + longitudeTerm * Math.cos(latitude * radians) * Math.cos(lat * radians);
  return 6371 * 2 * Math.asin(Math.sqrt(Math.min(1, square)));
}

function walkingDirections(place, station) {
  const origin = station ? { origin: diningDirectory.areas[station].join(',') } : {};
  return mapsUrl('dir', { ...origin, destination: [place.lat, place.lon].join(','), travelmode: 'walking' });
}

function restaurantDetails(index, caption) {
  const id = 'restaurant-' + (index + 1);
  const anchor = link('#' + id, caption, 'quiet-link');
  anchor.addEventListener('click', (event) => {
    event.preventDefault();
    byId(id)?.focus();
  });
  return anchor;
}

function distanceText(distance) {
  const meters = Math.round(distance * 100) * 10;
  if (meters < 30) return t('出発点のすぐ近く');
  return meters < 1000
    ? t('出発点から直線 約{0}m', meters)
    : t('出発点から直線 約{0}km', (meters / 1000).toFixed(1));
}

// Streets are longer than the straight line, so the distance is stretched by 30 percent and walked at the usual 80 m a minute.
function walkingMinutes(distance) {
  return Math.max(1, Math.round(distance * 1000 * 1.3 / 80));
}

const categoryIcons = { '丼・定食': '🍚', '洋食': '🍝', 'ラーメン・中華': '🍜', 'うどん': '🍜', '和食': '🍱', 'カフェ・軽食': '☕' };

function diningTag(text, className = '') {
  return element('span', 'tag ' + className, text);
}

// Independent shops carry their own English text; chain names are translated through t().
function placeName(place) {
  return siteLanguage !== 'ja' && place.name_en ? place.name_en : t(place.name);
}

function localText(place, field) {
  return (siteLanguage !== 'ja' && place[field + '_en']) || place[field];
}

function placeCategory(place) {
  return place.category ?? diningDirectory.categories[place.group];
}

function menuTitle(menu) {
  return siteLanguage !== 'ja' && menu.title_en ? menu.title_en : menu.title;
}

// What a shop told the Tokyo Metropolitan Government it does, in the order the list shows it.
const localEfforts = [
  ['veg', '野菜たっぷりのメニュー', 'tag-veg'],
  ['balance', '栄養バランスに配慮したメニュー', 'tag-veg'],
  ['salt', '減塩の工夫', ''],
  ['senior', '高齢者に配慮したメニュー', ''],
];
const saltLabels = { care: '減塩に配慮', seasoning: '減塩調味料を使用', side: '調味料を別添えにできる', pickles: '漬物などを省ける' };
const menuKinds = { veg: '野菜たっぷり', balance: '栄養バランス' };

// Matches of both kinds: shops with prices (chains, with menu examples) and independent shops (no price known).
function findDining(origin, { ceiling, vegetables, radius, category, kind }) {
  const local = kind === 'chain' ? [] : (diningDirectory.local_places ?? [])
    .filter((place) => (!category || place.category === category) && (!vegetables || place.efforts.includes('veg')))
    .map((place) => ({ place, local: true, distance: diningDistance(origin, place), meals: [] }))
    .filter((result) => result.distance <= radius)
    .sort((a, b) => a.distance - b.distance);
  const chain = kind === 'local' ? [] : diningDirectory.places
    .filter((place) => !category || diningDirectory.categories[place.group] === category)
    .map((place) => ({
      place,
      distance: diningDistance(origin, place),
      meals: diningDirectory.menus[place.group].filter((meal) => meal.price <= ceiling && (!vegetables || meal.vegetables)).sort((a, b) => a.price - b.price),
    }))
    .filter((result) => result.distance <= radius && result.meals.length)
    .sort((a, b) => a.distance - b.distance);
  return { local, chain };
}

// The line shown for a result where space is tight (map popups).
function resultLine(result) {
  if (result.local) return (result.place.menus[0] ? menuTitle(result.place.menus[0]) + ' · ' : '') + t('価格は未確認');
  return t(result.meals[0].title) + ' · ' + t('{0}円', result.meals[0].price.toLocaleString('ja-JP'));
}

function diningMeal(meal, ceiling) {
  const row = element('li', 'dining-meal');
  const head = element('div', 'dining-meal-head');
  head.append(
    element('span', 'dining-meal-title', t(meal.title)),
    element('strong', 'dining-price', t('{0}円', meal.price.toLocaleString('ja-JP'))),
  );
  const notes = element('div', 'dining-meal-notes');
  if (meal.vegetables) notes.append(diningTag(t('野菜つき'), 'tag-veg'));
  if (Number.isFinite(ceiling)) {
    const left = ceiling - meal.price;
    notes.append(diningTag(left === 0 ? t('予算ちょうど') : t('予算まであと{0}円', left.toLocaleString('ja-JP'))));
  }
  meal.sources.forEach((url, index) => {
    const label = t('公式メニュー') + (meal.sources.length > 1 ? ' ' + (index + 1) : '');
    const source = link(url, label, 'quiet-link');
    // Several dishes on one card each have an "official menu" link, so say which dish it belongs to.
    source.setAttribute('aria-label', t(meal.title) + ' ' + label);
    notes.append(source);
  });
  row.append(head, notes);
  return row;
}

// The tags every card starts with: cuisine, then marks such as "nearest".
function cardTags(category, first, badges) {
  const tags = element('div', 'dining-tags');
  const icon = element('span', 'dining-icon', categoryIcons[category] ?? '🍽');
  icon.setAttribute('aria-hidden', 'true');
  const kind = diningTag('', 'tag-kind');
  kind.append(icon, document.createTextNode(t(category)));
  tags.append(...first, kind, ...badges.map((text) => diningTag(text, 'tag-highlight')));
  return tags;
}

function cardDistance(distance) {
  const where = element('p', 'dining-where');
  where.append(element('span', '', distanceText(distance)), element('span', '', t('徒歩約{0}分', walkingMinutes(distance))));
  return where;
}

// An independent shop: no price is known, so the card shows what the shop reported and how to check the rest.
function localCard({ place, distance }, index, station, { badges = [] } = {}) {
  const card = element('article', 'panel contact dining-card dining-local');
  card.id = 'restaurant-' + (index + 1);
  card.tabIndex = -1;
  const tags = cardTags(placeCategory(place), [diningTag(t('地元の個人店'), 'tag-local')], badges);
  const efforts = element('div', 'dining-tags');
  for (const [key, label, className] of localEfforts) {
    if (place.efforts.includes(key)) efforts.append(diningTag(t(label), className));
  }
  const info = element('dl', 'dining-info');
  const row = (label, ...content) => {
    const detail = element('dd');
    detail.append(...content);
    info.append(element('dt', '', t(label)), detail);
  };
  const lines = (texts) => texts.flatMap((text, number) => (number ? [document.createElement('br'), text] : [text]));
  if (place.menus.length) {
    row('店が登録したメニュー', ...lines(place.menus.map((menu) => t('{0}：{1}', t(menuKinds[menu.kind]), menuTitle(menu)))));
  }
  if (place.salt.length) row('減塩のしくみ', place.salt.map((key) => t(saltLabels[key])).join(siteLanguage === 'ja' ? '、' : ', '));
  row('営業時間', localText(place, 'hours'));
  row('定休日', localText(place, 'closed'));
  row('住所', place.address);
  if (place.phone) row('電話', link('tel:' + place.phone.replace(/-/g, ''), place.phone, 'quiet-link'));
  const price = element('p', 'dining-unknown', t('価格は未確認です。東京都の一覧に価格がないためです。予算内かどうかは、電話か店頭のメニューで確認してください。'));
  const actions = element('div', 'actions');
  actions.append(
    link(walkingDirections(place, station), t('Google マップで徒歩ルート'), 'button primary'),
    link(mapsUrl('search', { query: place.name + ' ' + place.address }), t('Google マップで店名を検索'), 'button secondary'),
    link(place.url, t('東京都の登録ページ'), 'button secondary'),
  );
  card.append(element('h4', '', (index + 1) + '. ' + placeName(place)), tags, cardDistance(distance), efforts, info);
  if (place.note) card.append(element('p', 'small muted dining-note', localText(place, 'note')));
  card.append(price, actions);
  return card;
}

function diningCard({ place, distance, meals }, index, station, { ceiling, badges = [] } = {}) {
  const card = element('article', 'panel contact dining-card');
  card.id = 'restaurant-' + (index + 1);
  card.tabIndex = -1;
  const tags = cardTags(placeCategory(place), [], badges);
  const where = cardDistance(distance);
  const list = element('ul', 'dining-menu');
  list.append(...meals.map((meal) => diningMeal(meal, ceiling)));
  const actions = element('div', 'actions');
  const coordinates = [place.lat, place.lon].join(',');
  actions.append(
    link(walkingDirections(place, station), t('Google マップで徒歩ルート'), 'button primary'),
    link(mapsUrl('search', { query: coordinates }), t('Google マップで店舗の位置'), 'button secondary'),
    link(place.url, t('公式の店舗情報（営業時間）'), 'button secondary'),
  );
  card.append(element('h4', '', (index + 1) + '. ' + placeName(place)), tags, where, list, actions);
  return card;
}

// Three tiles above the list answer the usual first questions: how many, how cheap, how close.
function diningSummary(found, cheapest, nearest) {
  const box = element('dl', 'facts dining-summary');
  const tile = (label, value, sub) => {
    const cell = element('div');
    const detail = element('dd', '', value);
    if (sub) detail.append(element('span', 'sub', sub));
    cell.append(element('dt', '', label), detail);
    box.append(cell);
  };
  tile(t('条件に合う店'), t('{0}店', found.local.length + found.chain.length),
    found.local.length && found.chain.length ? t('個人店{0}・チェーン{1}', found.local.length, found.chain.length) : '');
  if (cheapest) tile(t('いちばん安い例'), t('{0}円', cheapest.meals[0].price.toLocaleString('ja-JP')), placeName(cheapest.place));
  else tile(t('いちばん安い例'), t('なし'), t('価格を確認できた店は、この条件にありません'));
  tile(t('いちばん近い店'), t('徒歩約{0}分', walkingMinutes(nearest.distance)), placeName(nearest.place));
  return box;
}

function plotDining(matches, origin, start) {
  const figure = byId('dining-map');
  const plot = byId('dining-plot');
  figure.hidden = matches.length === 0;
  plot.replaceChildren();
  figure.querySelector('.map-selection')?.remove();
  if (!matches.length) return;
  const scale = Math.max(0.25, ...matches.map(({ distance }) => distance));
  const axes = element('span', 'map-north', '↑ ' + t('北'));
  const originMarker = element('span', 'map-origin');
  originMarker.setAttribute('aria-hidden', 'true');
  const markerList = element('div', 'map-selection');
  const groups = [];
  const longitudeScale = 111.32 * Math.cos(origin[0] * Math.PI / 180);
  matches.forEach(({ place }, index) => {
    const x = 50 + 34 * (place.lon - origin[1]) * longitudeScale / scale;
    const y = 50 - 34 * (place.lat - origin[0]) * 111.32 / scale;
    const nearby = groups.find((group) => Math.hypot(group.x - x, group.y - y) < 20);
    if (nearby) nearby.indices.push(index);
    else groups.push({ x, y, indices: [index] });
  });
  function restaurantLink(index) {
    const label = (index + 1) + '. ' + placeName(matches[index].place);
    return restaurantDetails(index, label);
  }
  plot.append(axes, originMarker);
  for (const { x, y, indices } of groups) {
    const title = indices.map((index) => (index + 1) + '. ' + placeName(matches[index].place)).join(' / ');
    const pin = action(indices.length === 1 ? String(indices[0] + 1) : String(indices[0] + 1) + '+', () => {
      markerList.replaceChildren(element('p', '', t('選んだ位置の店舗')), ...indices.map(restaurantLink));
      markerList.querySelector('a').focus();
    });
    pin.className = 'map-pin';
    pin.style.left = x + '%';
    pin.style.top = y + '%';
    pin.setAttribute('aria-label', title);
    plot.append(pin);
  }
  markerList.append(element('p', 'small muted', t('出発点: {0}', start)));
  figure.append(markerList);
}

function setStreetVisible(visible) {
  streetElement.hidden = streetLegend.hidden = streetReset.hidden = !visible;
  streetDrag.hidden = !visible || !coarsePointer;
  byId('dining-plot').hidden = byId('dining-plot-legend').hidden = visible;
  byId('dining-map').querySelector('.map-selection')?.toggleAttribute('hidden', visible);
  streetButton.hidden = visible;
}

function loadLeaflet() {
  if (streetLibrary) return streetLibrary;
  const css = document.createElement('link');
  const js = document.createElement('script');
  const cdn = 'https://unpkg.com/leaflet@1.9.4/dist/';
  css.rel = 'stylesheet';
  css.href = cdn + 'leaflet.css';
  css.integrity = 'sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=';
  js.src = cdn + 'leaflet.js';
  js.integrity = 'sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=';
  const load = (node) => new Promise((resolve, reject) => {
    node.crossOrigin = 'anonymous';
    node.addEventListener('load', resolve, { once: true });
    node.addEventListener('error', reject, { once: true });
    document.head.append(node);
  });
  streetLibrary = Promise.all([load(css), load(js)]).catch((error) => {
    css.remove();
    js.remove();
    streetLibrary = undefined;
    throw error;
  });
  return streetLibrary;
}

function stopStreetMap() {
  streetMap?.remove();
  streetMap = undefined;
  streetDrag.setAttribute('aria-pressed', 'false');
}

function streetUnavailable() {
  stopStreetMap();
  streetRequested = false;
  streetButton.disabled = false;
  setStreetVisible(false);
  streetStatus.textContent = t('道路地図を読み込めませんでした。位置図と店舗一覧を引き続き使えます。');
}

function fitStreetMap() {
  if (!streetMap || !mapSearch?.matches.length) return;
  const { origin, matches } = mapSearch;
  streetMap.fitBounds([origin, ...matches.map(({ place }) => [place.lat, place.lon])],
    { padding: [30, 30], maxZoom: 16, animate: false });
  drawStreetMarkers();
}

// Restaurants whose pins would overlap at the current zoom share one pin, so every pin stays
// at least one finger wide. Zooming in splits a shared pin again.
function clusterResults(matches) {
  const groups = [];
  matches.forEach(({ place }, index) => {
    const point = streetMap.latLngToContainerPoint([place.lat, place.lon]);
    const nearby = groups.find((group) => group.point.distanceTo(point) < pinSpacing);
    if (nearby) nearby.indices.push(index);
    else groups.push({ point, indices: [index] });
  });
  return groups;
}

function drawStreetMarkers() {
  if (!streetMap || !mapSearch) return;
  const { matches, origin, start, station } = mapSearch;
  streetMarkers.clearLayers();
  L.circleMarker(origin, { radius: 9, color: '#fff', weight: 3, fillColor: '#255ca2', fillOpacity: 1 })
    .bindTooltip(element('span', '', t('出発点: {0}', start))).addTo(streetMarkers);
  for (const { indices } of clusterResults(matches)) {
    const points = indices.map((index) => [matches[index].place.lat, matches[index].place.lon]);
    const center = [points.reduce((sum, [lat]) => sum + lat, 0) / points.length, points.reduce((sum, [, lon]) => sum + lon, 0) / points.length];
    const content = element('div', 'street-popup');
    const titles = [];
    for (const index of indices) {
      const { place } = matches[index];
      const name = placeName(place);
      const card = element('div', 'street-popup-store');
      titles.push((index + 1) + '. ' + name);
      card.append(element('strong', '', (index + 1) + '. ' + name),
        element('p', '', resultLine(matches[index])),
        restaurantDetails(index, t('店舗とメニューの詳細')),
        link(walkingDirections(place, station), t('Google マップで徒歩ルート'), 'quiet-link'));
      content.append(card);
    }
    const shared = indices.length > 1;
    if (shared && streetMap.getZoom() < streetMap.getMaxZoom()) {
      content.prepend(action(t('拡大して分けて見る'), () => {
        streetMap.fitBounds(points, { padding: [70, 70], maxZoom: 18 });
      }));
    }
    const pin = element('span', 'street-pin-number' + (shared ? ' shared' : ''), shared ? t('{0}店', indices.length) : String(indices[0] + 1));
    L.marker(center, {
      title: titles.join(' / '),
      icon: L.divIcon({ html: pin, className: 'street-pin', iconSize: shared ? [56, 44] : [44, 44] }),
    }).bindPopup(content, { maxWidth: 225, maxHeight: 235 }).addTo(streetMarkers);
  }
}

function renderStreetMap() {
  if (!streetRequested || !window.L || !byId('dining').open || !mapSearch?.matches.length) return;
  setStreetVisible(true);
  if (!streetMap) {
    // On touch screens one finger keeps scrolling the page; two fingers move the map.
    streetMap = L.map(streetElement, { minZoom: 10, maxZoom: 19, scrollWheelZoom: false, dragging: !coarsePointer, tap: false });
    streetMap.attributionControl.setPrefix(false);
    L.control.scale({ imperial: false }).addTo(streetMap);
    streetMarkers = L.layerGroup().addTo(streetMap);
    streetMap.on('zoomend', drawStreetMarkers);
    const tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      keepBuffer: 1,
      updateWhenIdle: true,
      updateWhenZooming: false,
      referrerPolicy: 'strict-origin-when-cross-origin',
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    });
    tiles.on('tileerror', (event) => {
      event.tile.classList.add('tile-failed');
    });
    tiles.on('load', () => {
      queueMicrotask(() => {
        if (!streetMap?.hasLayer(tiles)) return;
        const visibleTiles = tiles.getContainer()?.querySelectorAll('img.leaflet-tile-loaded');
        if (![...visibleTiles ?? []].some((tile) => !tile.classList.contains('tile-failed'))) streetUnavailable();
        else streetStatus.textContent = '';
      });
    });
    tiles.addTo(streetMap);
  }
  streetMap.invalidateSize({ pan: false });
  fitStreetMap();
}

streetButton.addEventListener('click', async () => {
  streetButton.disabled = true;
  streetRequested = true;
  streetStatus.textContent = t('道路地図を読み込んでいます。');
  try {
    await loadLeaflet();
    renderStreetMap();
    if (!streetMap) streetStatus.textContent = '';
  } catch {
    streetUnavailable();
  } finally {
    streetButton.disabled = false;
  }
});
streetReset.addEventListener('click', fitStreetMap);
streetDrag.addEventListener('click', () => {
  if (!streetMap) return;
  const enable = !streetMap.dragging.enabled();
  if (enable) streetMap.dragging.enable();
  else streetMap.dragging.disable();
  streetDrag.setAttribute('aria-pressed', String(enable));
});
byId('dining').addEventListener('toggle', () => {
  if (byId('dining').open) renderStreetMap();
  else stopStreetMap();
});

// When nothing matches, offer the single change that would show the nearest options.
function diningAdvice(origin, filters) {
  const { ceiling, vegetables, radius, category, kind } = filters;
  const nearby = (override = {}) => {
    const found = findDining(origin, { ...filters, ...override });
    return found.local.length + found.chain.length;
  };
  const advice = [];
  if (Number.isFinite(ceiling) && kind !== 'local') {
    const prices = diningDirectory.places
      .filter((place) => (!category || diningDirectory.categories[place.group] === category) && diningDistance(origin, place) <= radius)
      .flatMap((place) => diningDirectory.menus[place.group].filter((meal) => !vegetables || meal.vegetables).map((meal) => meal.price));
    const lowest = Math.min(...prices);
    if (prices.length && lowest > ceiling) advice.push(['ceiling', lowest, t('予算を{0}円にして探す', lowest)]);
  }
  const radii = [...diningForm.elements.radius.options].map((option) => Number(option.value)).filter((value) => value > radius);
  const wider = radii.find((value) => nearby({ radius: value }));
  if (wider) advice.push(['radius', wider, t('範囲を{0}kmにして探す', wider)]);
  if (vegetables && nearby({ vegetables: false })) advice.push(['vegetables', false, t('野菜料理の条件をはずして探す')]);
  if (category && nearby({ category: '' })) advice.push(['category', '', t('料理の種類を指定せずに探す')]);
  if (kind && nearby({ kind: '' })) advice.push(['kind', '', t('お店のタイプを指定せずに探す')]);
  return advice;
}

function applyDiningAdvice([field, value]) {
  const form = diningForm.elements;
  if (field === 'vegetables') form.vegetables.checked = value;
  else form[field].value = String(value);
  showDining();
}

function showDining() {
  const data = new FormData(diningForm);
  const station = diningStation.value;
  const origin = diningOrigin ?? diningDirectory.areas[station];
  const ceiling = data.get('ceiling') ? Number(data.get('ceiling')) : Infinity;
  const vegetables = data.has('vegetables');
  const radius = Number(data.get('radius'));
  const category = data.get('category');
  const kind = data.get('kind');
  const found = findDining(origin, { ceiling, vegetables, radius, category, kind });
  const sortByPrice = data.get('sort') === 'price';
  // Independent shops have no price to sort by, so they stay first and keep their order by distance.
  if (sortByPrice) found.chain.sort((a, b) => a.meals[0].price - b.meals[0].price || a.distance - b.distance);
  const matches = [...found.local, ...found.chain];
  const start = t(diningOrigin ? '現在地' : station);
  diningStatus.textContent = matches.length
    ? t('{0}から、条件に合う登録店 {1}件（{2}）', start, matches.length, t(sortByPrice ? '安い順' : '近い順'))
    : t('{0}から、条件に合う登録店はありませんでした。範囲や予算を変えて探せます。', start);
  syncCeilingChips();
  // With several results, mark the closest and the cheapest so the choice is easy to see.
  const nearest = matches.reduce((best, result) => (result.distance < best.distance ? result : best), matches[0]);
  const cheapest = found.chain.reduce((best, result) => (!best || result.meals[0].price < best.meals[0].price ? result : best), undefined);
  const cards = matches.map((result, index) => (result.local ? localCard : diningCard)(result, index, station, {
    ceiling,
    badges: [
      matches.length > 1 && result === nearest ? t('いちばん近い') : '',
      found.chain.length > 1 && result === cheapest ? t('いちばん安い') : '',
    ].filter(Boolean),
  }));
  diningResults.replaceChildren();
  plotDining(matches, origin, start);
  mapSearch = { matches, origin, start, station };
  if (matches.length) renderStreetMap();
  else stopStreetMap();
  if (matches.length) {
    const section = (title, results, offset) => results.length
      ? [element('h3', 'dining-section-title', t(title, results.length)), ...cards.slice(offset, offset + results.length)]
      : [];
    const source = diningDirectory.local_source;
    diningResults.append(
      diningSummary(found, cheapest, nearest),
      ...found.local.length ? [element('p', 'muted small dining-prices',
        t('個人店は、東京都の「からだ気くばりメニュー店」の一覧（{0}現在）と、東京都ウォーキングマップの各店のページ（{1}確認）にもとづきます。野菜・栄養バランス・減塩などの取り組みは各店の申告で、価格は載っていないため未確認です。位置は住所からの概算です。',
          checkedDate(source.list_date), checkedDate(source.checked_on)))] : [],
      ...found.chain.length ? [element('p', 'muted small dining-prices',
        t('{0}に確認した公式メニューの税込例です。店舗や時間帯によって変わります。', checkedDate(diningDirectory.checked_on)))] : [],
      element('p', 'muted small dining-prices',
        t('営業時間・定休日は店舗ごとに異なるため、出かける前に各店の公式ページか電話で確認してください。') + ' ' +
        t('徒歩の目安は、直線距離の1.3倍を分速80mで歩く場合の概算です。実際の道のりと時間は「Google マップで徒歩ルート」で確認してください。')),
      ...section('地元の個人店（{0}店）', found.local, 0),
      ...section('チェーン店（メニュー例と税込価格あり・{0}店）', found.chain, found.local.length),
    );
  } else {
    const box = element('div', 'panel recovery');
    const far = diningOrigin && Math.min(...[...diningDirectory.places, ...diningDirectory.local_places ?? []].map((place) => diningDistance(origin, place))) > 8;
    if (far) box.append(element('p', 'small', t('登録店は西東京市と近隣だけです。現在地の近くのお店は、下のGoogle マップで探せます。')));
    const choices = element('div', 'recovery-actions');
    for (const entry of diningAdvice(origin, { ceiling, vegetables, radius, category, kind })) {
      choices.append(action(entry[2], () => applyDiningAdvice(entry)));
    }
    if (choices.children.length) box.append(element('p', 'small', t('次のどれかを選ぶと、候補が見つかります。')), choices);
    if (box.children.length) diningResults.replaceChildren(box);
  }
  const terms = [vegetables ? '野菜料理' : '手頃な価格', category || '定食'].join(' ');
  byId('dining-fallback').href = mapsUrl('search', { query: diningOrigin ? terms : terms + ' ' + station });
}

// The budget buttons fill in the box for people who would rather tap than type.
const ceilingInput = diningForm.elements.ceiling;
const ceilingChips = [...document.querySelectorAll('#dining-budget-presets button')];
function syncCeilingChips() {
  for (const chip of ceilingChips) chip.setAttribute('aria-pressed', String(chip.dataset.ceiling === ceilingInput.value));
}
for (const chip of ceilingChips) {
  chip.addEventListener('click', () => {
    ceilingInput.value = chip.dataset.ceiling;
    if (diningDirectory) showDining();
    else syncCeilingChips();
  });
}
ceilingInput.addEventListener('input', syncCeilingChips);

function showCoverage() {
  const chains = new Set(diningDirectory.places.map((place) => place.group)).size;
  byId('dining-coverage').textContent = t('登録店は、西東京市と近隣の個人店{0}店と、チェーン店{1}店舗（{2}チェーン）です。ここにないお店は、下のGoogle マップで探せます。',
    diningDirectory.local_places.length, diningDirectory.places.length, chains);
}

diningForm.addEventListener('submit', (event) => {
  event.preventDefault();
  if (diningDirectory) showDining();
});
diningStation.addEventListener('change', () => {
  if (!diningStation.value) return;
  locationRequest += 1;
  diningOrigin = undefined;
  diningStation.options[0].disabled = true;
  locateDining.disabled = !navigator.geolocation;
  showDining();
});
locateDining.addEventListener('click', () => {
  if (!navigator.geolocation) return;
  const request = ++locationRequest;
  locateDining.disabled = true;
  diningStatus.textContent = t('現在地を取得しています。');
  navigator.geolocation.getCurrentPosition(({ coords }) => {
    if (request !== locationRequest) return;
    locateDining.disabled = false;
    diningOrigin = [coords.latitude, coords.longitude].map((value) => Math.round(value * 1000) / 1000);
    diningStation.selectedIndex = 0;
    diningStation.options[0].disabled = false;
    showDining();
  }, (error) => {
    if (request !== locationRequest) return;
    locateDining.disabled = false;
    diningStatus.textContent = error?.code === 1
      ? t('現在地の利用が許可されていません。選んだ駅から探しています。')
      : t('現在地を取得できませんでした。駅を選んでも検索できます。');
  }, { timeout: 10000 });
});

function noLocationNote() {
  locateNote.textContent = t('このブラウザーでは現在地を使えません。駅を選んで探せます。');
}

fetch('data/dining_directory.json').then((response) => {
  if (!response.ok) throw new Error('Dining directory unavailable');
  return response.json();
}).then((data) => {
  data.local_places ??= [];
  diningDirectory = data;
  const currentLocation = new Option(t('現在地'), '');
  currentLocation.disabled = true;
  diningStation.append(currentLocation, ...Object.keys(data.areas).map((name) => new Option(t(name), name)));
  const categories = new Set([...Object.values(data.categories), ...data.local_places.map((place) => place.category)]);
  diningCategory.append(...[...categories].map((name) => new Option(t(name), name)));
  diningStation.selectedIndex = 1;
  diningStation.disabled = false;
  diningForm.querySelector('[type="submit"]').disabled = false;
  for (const chip of ceilingChips) chip.disabled = false;
  locateDining.disabled = !navigator.geolocation;
  if (!navigator.geolocation) noLocationNote();
  showCoverage();
  showDining();
}).catch(() => {
  diningLoadFailed = true;
  diningStatus.textContent = t('登録店の情報を読み込めませんでした。Google マップで周辺のお店を探せます。');
});

document.addEventListener('kurashi-language-change', () => {
  if (!navigator.geolocation) noLocationNote();
  if (diningLoadFailed) {
    diningStatus.textContent = t('登録店の情報を読み込めませんでした。Google マップで周辺のお店を探せます。');
  } else if (diningDirectory) {
    for (const option of diningStation.options) option.textContent = t(option.value || '現在地');
    for (const option of diningCategory.options) option.textContent = t(option.value || '指定なし');
    showCoverage();
    showDining();
  }
});
