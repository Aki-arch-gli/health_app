const diningForm = byId('dining-form');
const diningStation = byId('dining-station');
const locateDining = byId('dining-locate');
const diningStatus = byId('dining-status');
const diningResults = byId('dining-results');
const diningCategory = byId('dining-category');
let diningDirectory;
let diningOrigin;
let locationRequest = 0;
let diningLoadFailed = false;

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
    link(mapsUrl('dir', { ...(station ? { origin: diningDirectory.areas[station].join(',') } : {}), destination: coordinates, travelmode: 'walking' }), t('Google マップで徒歩ルート'), 'button secondary'),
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
    const anchor = link('#restaurant-' + (index + 1), label, 'quiet-link');
    anchor.addEventListener('click', () => byId('restaurant-' + (index + 1)).focus({ preventScroll: true }));
    return anchor;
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
