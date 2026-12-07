// The eat-out section is a hub of links: Google Maps searches near a chosen place, the Google Maps and official
// menu pages of common chains, and the official lists of health-conscious restaurants. The app keeps no
// restaurant names, prices or menus of its own, so nothing here goes out of date or copies another site's data.
const linksCheckedOn = '2026-12-07';

// "2026-11-26" reads as 2026年11月26日 in Japanese; other languages keep the plain date.
function checkedDate(day) {
  const parts = /^(\d{4})-(\d{2})-(\d{2})$/.exec(day ?? '');
  return parts && siteLanguage === 'ja' ? `${parts[1]}年${Number(parts[2])}月${Number(parts[3])}日` : day;
}

const diningPlace = byId('dining-place');
const diningKind = byId('dining-kind');
const diningConcerns = byId('dining-concerns');
const diningSearch = byId('dining-search');
const diningQuery = byId('dining-query');
const placeChips = byId('dining-places');
const chainList = byId('dining-chains');

const stations = ['田無駅周辺', 'ひばりヶ丘駅周辺', '保谷駅周辺', '東伏見駅周辺', '東久留米駅周辺', '武蔵境駅周辺', '花小金井駅周辺'];
const chains = [
  { name: '松屋', kind: '丼・定食', menu: 'https://www.matsuyafoods.co.jp/matsuya/menu/' },
  { name: '吉野家', kind: '丼・定食', menu: 'https://www.yoshinoya.com/menu/' },
  { name: '大戸屋', kind: '定食', menu: 'https://www.ootoya.com/menu' },
  { name: '丸亀製麺', kind: 'うどん', menu: 'https://jp.marugame.com/menu/' },
  { name: 'サイゼリヤ', kind: '洋食', menu: 'https://www.saizeriya.co.jp/menu/' },
  { name: '日高屋', kind: 'ラーメン・中華', menu: 'https://hidakaya.hiday.co.jp/hits/ja/menu/1/list/1.html' },
];

function mapsUrl(section, params) {
  return 'https://www.google.com/maps/' + section + '/?' + new URLSearchParams({ api: '1', ...params });
}

// Every link leaves the app, so it opens in a new tab and the person keeps their place here.
function outbound(href, text, className) {
  const anchor = link(href, text, className);
  anchor.target = '_blank';
  anchor.rel = 'noopener noreferrer';
  return anchor;
}

function chainRow(chain, place) {
  const name = t(chain.name);
  const row = element('li', 'dining-link-row');
  const title = element('div', 'dining-link-title');
  title.append(element('strong', '', name), element('span', 'muted small', t(chain.kind)));
  // Google Maps does the searching, so the words stay Japanese in every language.
  const map = outbound(mapsUrl('search', { query: [chain.name, place].filter(Boolean).join(' ') }), t('Google マップで探す'), 'button secondary');
  map.setAttribute('aria-label', t('{0}を Google マップで探す', name));
  const menu = outbound(chain.menu, t('公式メニュー'), 'quiet-link');
  menu.setAttribute('aria-label', t('{0}の公式メニュー', name));
  const actions = element('div', 'dining-link-actions');
  actions.append(map, menu);
  row.append(title, actions);
  return row;
}

function showSearch() {
  const place = diningPlace.value.trim().replace(/\s+/g, ' ');
  const concern = document.querySelector('#dining-concerns input:checked')?.value;
  const query = [concern, diningKind.value, place].filter(Boolean).join(' ');
  diningSearch.href = mapsUrl('search', { query });
  diningQuery.textContent = t('検索する言葉：{0}', query);
  for (const chip of placeChips.children) chip.setAttribute('aria-pressed', String(chip.dataset.place === place));
  chainList.replaceChildren(...chains.map((chain) => chainRow(chain, place)));
}

// The station buttons fill in the box for people who would rather tap than type. The last one clears it,
// which leaves the choice of area to Google Maps (the person's position or the map it is showing).
function showPlaceChips() {
  const chip = (place, label) => {
    const button = action(label, () => {
      diningPlace.value = place;
      showSearch();
    }, 'chip-button');
    button.dataset.place = place;
    button.setAttribute('aria-pressed', 'false');
    return button;
  };
  placeChips.replaceChildren(...stations.map((name) => chip(name, t(name))), chip('', t('現在地の付近')));
}

function showCoverage() {
  byId('dining-coverage').textContent = t('リンクは{0}に開けることを確認しました。', checkedDate(linksCheckedOn));
}

function showDining() {
  showPlaceChips();
  showCoverage();
  showSearch();
}

diningPlace.addEventListener('input', showSearch);
diningKind.addEventListener('change', showSearch);
diningConcerns.addEventListener('change', showSearch);
document.addEventListener('kurashi-language-change', showDining);
showDining();
