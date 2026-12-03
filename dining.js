const diningForm = byId('dining-form');
const diningStation = byId('dining-station');
const locateDining = byId('dining-locate');
const diningStatus = byId('dining-status');
const diningResults = byId('dining-results');
let diningDirectory;
let diningOrigin;
let locationRequest = 0;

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

function diningCard({ place, distance, meals }) {
  const card = element('article', 'panel contact');
  const list = element('ul', 'dining-menu');
  for (const meal of meals) {
    const row = element('li', '', meal.title + ' ' + meal.price.toLocaleString('ja-JP') + '円');
    meal.sources.forEach((url, index) => row.append(link(url, '公式メニュー' + (meal.sources.length > 1 ? ' ' + (index + 1) : ''))));
    list.append(row);
  }
  const actions = element('div', 'actions');
  actions.append(
    link(mapsUrl('dir', { destination: [place.lat, place.lon].join(',') }), 'Google マップで行き方を見る', 'button secondary'),
    link(place.url, '公式の店舗情報', 'quiet-link'),
  );
  card.append(element('h3', '', place.name), element('p', 'muted small', '出発点から直線 約' + Math.round(distance * 1000 / 10) * 10 + 'm'), list, actions);
  return card;
}

function showDining() {
  const data = new FormData(diningForm);
  const station = diningStation.value;
  const origin = diningOrigin ?? diningDirectory.areas[station];
  const ceiling = data.get('ceiling') ? Number(data.get('ceiling')) : Infinity;
  const vegetables = data.has('vegetables');
  const radius = Number(data.get('radius'));
  const matches = diningDirectory.places
    .map((place) => ({
      place,
      distance: diningDistance(origin, place),
      meals: diningDirectory.menus[place.group].filter((meal) => meal.price <= ceiling && (!vegetables || meal.vegetables)),
    }))
    .filter((result) => result.distance <= radius && result.meals.length)
    .sort((a, b) => a.distance - b.distance);
  const start = diningOrigin ? '現在地' : station;
  diningStatus.textContent = matches.length
    ? start + 'から、条件に合う登録店 ' + matches.length + '件（近い順）'
    : start + 'から、条件に合う登録店はありませんでした。範囲や予算を変えて探せます。';
  diningResults.replaceChildren(...matches.map(diningCard));
  if (matches.length) diningResults.append(element('p', 'muted small', diningDirectory.checked_on + 'に確認した公式メニューの税込例です。店舗や時間帯によって変わります。'));
  const terms = vegetables ? '野菜料理 定食' : '手頃な価格 定食';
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
  diningStatus.textContent = '現在地を取得しています。';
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
    diningStatus.textContent = '現在地を取得できませんでした。駅を選んでも検索できます。';
  }, { timeout: 10000 });
});

fetch('data/dining_directory.json').then((response) => {
  if (!response.ok) throw new Error('Dining directory unavailable');
  return response.json();
}).then((data) => {
  diningDirectory = data;
  const currentLocation = new Option('現在地', '');
  currentLocation.disabled = true;
  diningStation.append(currentLocation, ...Object.keys(data.areas).map((name) => new Option(name, name)));
  diningStation.selectedIndex = 1;
  diningStation.disabled = false;
  diningForm.querySelector('[type="submit"]').disabled = false;
  locateDining.disabled = !navigator.geolocation;
  showDining();
}).catch(() => {
  diningStatus.textContent = '登録店の情報を読み込めませんでした。Google マップで周辺のお店を探せます。';
});
