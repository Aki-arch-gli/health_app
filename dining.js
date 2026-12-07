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
  return meters < 30 ? t('出発点のすぐ近く') : t('出発点から直線 約{0}m', meters);
}

function diningCard({ place, distance, meals }, index, station) {
  const card = element('article', 'panel contact');
  card.id = 'restaurant-' + (index + 1);
  card.tabIndex = -1;
  const list = element('ul', 'dining-menu');
  for (const meal of meals) {
    const row = element('li', '', t(meal.title) + ' · ' + t('{0}円', meal.price.toLocaleString('ja-JP')));
    meal.sources.forEach((url, index) => {
      const label = t('公式メニュー') + (meal.sources.length > 1 ? ' ' + (index + 1) : '');
      const source = link(url, label);
      // Several dishes on one card each have an "official menu" link, so say which dish it belongs to.
      source.setAttribute('aria-label', t(meal.title) + ' ' + label);
      row.append(document.createTextNode(' '), source);
    });
    list.append(row);
  }
  const actions = element('div', 'actions');
  const coordinates = [place.lat, place.lon].join(',');
  actions.append(
    link(walkingDirections(place, station), t('Google マップで徒歩ルート'), 'button secondary'),
    link(mapsUrl('search', { query: coordinates }), t('Google マップで店舗の位置'), 'quiet-link'),
    link(place.url, t('公式の店舗情報（営業時間）'), 'quiet-link'),
  );
  card.append(element('h3', '', (index + 1) + '. ' + t(place.name)),
    element('p', 'muted small', t(diningDirectory.categories[place.group]) + ' · ' + distanceText(distance)),
    list, actions);
  return card;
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
    const label = (index + 1) + '. ' + t(matches[index].place.name);
    return restaurantDetails(index, label);
  }
  plot.append(axes, originMarker);
  for (const { x, y, indices } of groups) {
    const title = indices.map((index) => (index + 1) + '. ' + t(matches[index].place.name)).join(' / ');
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
      const { place, meals } = matches[index];
      const name = t(place.name);
      const card = element('div', 'street-popup-store');
      titles.push((index + 1) + '. ' + name);
      card.append(element('strong', '', (index + 1) + '. ' + name),
        element('p', '', t(meals[0].title) + ' · ' + t('{0}円', meals[0].price.toLocaleString('ja-JP'))),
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
function diningAdvice(data, origin, filters) {
  const { ceiling, vegetables, radius, category } = filters;
  const nearby = (override = {}) => {
    const next = { ceiling, vegetables, radius, category, ...override };
    return diningDirectory.places
      .filter((place) => !next.category || diningDirectory.categories[place.group] === next.category)
      .map((place) => ({
        distance: diningDistance(origin, place),
        meals: diningDirectory.menus[place.group].filter((meal) => meal.price <= next.ceiling && (!next.vegetables || meal.vegetables)),
      }))
      .filter((result) => result.distance <= next.radius && result.meals.length);
  };
  const advice = [];
  if (Number.isFinite(ceiling)) {
    const prices = diningDirectory.places
      .filter((place) => (!category || diningDirectory.categories[place.group] === category) && diningDistance(origin, place) <= radius)
      .flatMap((place) => diningDirectory.menus[place.group].filter((meal) => !vegetables || meal.vegetables).map((meal) => meal.price));
    const lowest = Math.min(...prices);
    if (prices.length && lowest > ceiling) advice.push(['ceiling', lowest, t('予算を{0}円にして探す', lowest)]);
  }
  const radii = [...diningForm.elements.radius.options].map((option) => Number(option.value)).filter((value) => value > radius);
  const wider = radii.find((value) => nearby({ radius: value }).length);
  if (wider) advice.push(['radius', wider, t('範囲を{0}kmにして探す', wider)]);
  if (vegetables && nearby({ vegetables: false }).length) advice.push(['vegetables', false, t('野菜料理の条件をはずして探す')]);
  if (category && nearby({ category: '' }).length) advice.push(['category', '', t('料理の種類を指定せずに探す')]);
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
  const matches = diningDirectory.places
    .filter((place) => !category || diningDirectory.categories[place.group] === category)
    .map((place) => ({
      place,
      distance: diningDistance(origin, place),
      meals: diningDirectory.menus[place.group].filter((meal) => meal.price <= ceiling && (!vegetables || meal.vegetables)).sort((a, b) => a.price - b.price),
    }))
    .filter((result) => result.distance <= radius && result.meals.length)
    .sort((a, b) => a.distance - b.distance);
  const sortByPrice = data.get('sort') === 'price';
  if (sortByPrice) matches.sort((a, b) => a.meals[0].price - b.meals[0].price || a.distance - b.distance);
  const start = t(diningOrigin ? '現在地' : station);
  diningStatus.textContent = matches.length
    ? t('{0}から、条件に合う登録店 {1}件（{2}）', start, matches.length, t(sortByPrice ? '安い順' : '近い順'))
    : t('{0}から、条件に合う登録店はありませんでした。範囲や予算を変えて探せます。', start);
  diningResults.replaceChildren(...matches.map((result, index) => diningCard(result, index, station)));
  plotDining(matches, origin, start);
  mapSearch = { matches, origin, start, station };
  if (matches.length) renderStreetMap();
  else stopStreetMap();
  if (matches.length) {
    diningResults.prepend(element('p', 'muted small dining-prices',
      t('{0}に確認した公式メニューの税込例です。店舗や時間帯によって変わります。', checkedDate(diningDirectory.checked_on)) + ' ' +
      t('営業時間・定休日は店舗ごとに異なるため、出かける前に各店の「公式の店舗情報」で確認してください。')));
  } else {
    const box = element('div', 'panel recovery');
    const far = diningOrigin && Math.min(...diningDirectory.places.map((place) => diningDistance(origin, place))) > 8;
    if (far) box.append(element('p', 'small', t('登録店は西東京市と近隣だけです。現在地の近くのお店は、下のGoogle マップで探せます。')));
    const choices = element('div', 'recovery-actions');
    for (const entry of diningAdvice(diningDirectory, origin, { ceiling, vegetables, radius, category })) {
      choices.append(action(entry[2], () => applyDiningAdvice(entry)));
    }
    if (choices.children.length) box.append(element('p', 'small', t('次のどれかを選ぶと、候補が見つかります。')), choices);
    if (box.children.length) diningResults.replaceChildren(box);
  }
  const terms = [vegetables ? '野菜料理' : '手頃な価格', category || '定食'].join(' ');
  byId('dining-fallback').href = mapsUrl('search', { query: diningOrigin ? terms : terms + ' ' + station });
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
  diningDirectory = data;
  const currentLocation = new Option(t('現在地'), '');
  currentLocation.disabled = true;
  diningStation.append(currentLocation, ...Object.keys(data.areas).map((name) => new Option(t(name), name)));
  diningCategory.append(...[...new Set(Object.values(data.categories))].map((name) => new Option(t(name), name)));
  diningStation.selectedIndex = 1;
  diningStation.disabled = false;
  diningForm.querySelector('[type="submit"]').disabled = false;
  locateDining.disabled = !navigator.geolocation;
  if (!navigator.geolocation) noLocationNote();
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
    showDining();
  }
});
