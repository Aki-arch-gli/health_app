const diningForm = byId('dining-form');
const diningStation = byId('dining-station');
const locateDining = byId('dining-locate');
const diningStatus = byId('dining-status');
const diningResults = byId('dining-results');
const diningCategory = byId('dining-category');
const streetElement = byId('dining-street');
const streetButton = byId('street-map-button');
const streetReset = byId('street-map-reset');
const streetLegend = byId('street-map-legend');
const streetStatus = byId('street-map-status');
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

function diningCard({ place, distance, meals }, index, station) {
  const card = element('article', 'panel contact');
  card.id = 'restaurant-' + (index + 1);
  card.tabIndex = -1;
  const list = element('ul', 'dining-menu');
  for (const meal of meals) {
    const row = element('li', '', t(meal.title) + ' · ' + t('{0}円', meal.price.toLocaleString('ja-JP')));
    meal.sources.forEach((url, index) => row.append(link(url, t('公式メニュー') + (meal.sources.length > 1 ? ' ' + (index + 1) : ''))));
    list.append(row);
  }
  const actions = element('div', 'actions');
  const coordinates = [place.lat, place.lon].join(',');
  actions.append(
    link(walkingDirections(place, station), t('Google マップで徒歩ルート'), 'button secondary'),
    link(mapsUrl('search', { query: coordinates }), t('Google マップで店舗の位置'), 'quiet-link'),
    link(place.url, t('公式の店舗情報'), 'quiet-link'),
  );
  card.append(element('h3', '', (index + 1) + '. ' + t(place.name)),
    element('p', 'muted small', t(diningDirectory.categories[place.group]) + ' · ' + t('出発点から直線 約{0}m', Math.round(distance * 100) * 10)),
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
}

function renderStreetMap() {
  if (!streetRequested || !window.L || !byId('dining').open || !mapSearch?.matches.length) return;
  setStreetVisible(true);
  const { matches, origin, start, station } = mapSearch;
  if (!streetMap) {
    streetMap = L.map(streetElement, { minZoom: 10, maxZoom: 19, scrollWheelZoom: false });
    streetMap.attributionControl.setPrefix(false);
    L.control.scale({ imperial: false }).addTo(streetMap);
    streetMarkers = L.layerGroup().addTo(streetMap);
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
  streetMarkers.clearLayers();
  L.circleMarker(origin, { radius: 9, color: '#fff', weight: 3, fillColor: '#255ca2', fillOpacity: 1 })
    .bindTooltip(element('span', '', t('出発点: {0}', start))).addTo(streetMarkers);
  const groups = [];
  matches.forEach((result, index) => {
    const point = [result.place.lat, result.place.lon];
    const nearby = groups.find((group) => diningDistance(group.point, result.place) < .035);
    if (nearby) nearby.indices.push(index);
    else groups.push({ point, indices: [index] });
  });
  for (const { point, indices } of groups) {
    const content = element('div', 'street-popup');
    const titles = [];
    for (const index of indices) {
      const { place, meals } = matches[index];
      const name = t(place.name);
      const card = element('div', 'street-popup-store');
      titles.push(name);
      card.append(element('strong', '', (index + 1) + '. ' + name),
        element('p', '', t(meals[0].title) + ' · ' + t('{0}円', meals[0].price.toLocaleString('ja-JP'))),
        restaurantDetails(index, t('店舗とメニューの詳細')),
        link(walkingDirections(place, station), t('Google マップで徒歩ルート'), 'quiet-link'));
      content.append(card);
    }
    const pin = element('span', 'street-pin-number', String(indices[0] + 1) + (indices.length > 1 ? '+' : ''));
    L.marker(point, {
      title: titles.join(' / '),
      icon: L.divIcon({ html: pin, className: 'street-pin', iconSize: [44, 44] }),
    }).bindPopup(content, { maxWidth: 225, maxHeight: 235 }).addTo(streetMarkers);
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
byId('dining').addEventListener('toggle', () => {
  if (byId('dining').open) renderStreetMap();
  else stopStreetMap();
});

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
  if (matches.length) diningResults.prepend(element('p', 'muted small dining-prices', t('{0}に確認した公式メニューの税込例です。店舗や時間帯によって変わります。', diningDirectory.checked_on)));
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
  }, () => {
    if (request !== locationRequest) return;
    locateDining.disabled = false;
    diningStatus.textContent = t('現在地を取得できませんでした。駅を選んでも検索できます。');
  }, { timeout: 10000 });
});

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
  showDining();
}).catch(() => {
  diningLoadFailed = true;
  diningStatus.textContent = t('登録店の情報を読み込めませんでした。Google マップで周辺のお店を探せます。');
});

document.addEventListener('kurashi-language-change', () => {
  if (diningLoadFailed) {
    diningStatus.textContent = t('登録店の情報を読み込めませんでした。Google マップで周辺のお店を探せます。');
  } else if (diningDirectory) {
    for (const option of diningStation.options) option.textContent = t(option.value || '現在地');
    for (const option of diningCategory.options) option.textContent = t(option.value || '指定なし');
    showDining();
  }
});
