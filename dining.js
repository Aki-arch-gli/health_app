// The eat-out section is a hub of links: Google Maps searches near a chosen place and the official lists of
// health-conscious restaurants. The app keeps no restaurant names, prices or menus of its own, so nothing here
// goes out of date or copies another site's data. Chain restaurants are easy to find without help, so they are not listed.
const linksCheckedOn = '2026-12-07';

// "2026-11-26" reads as 2026年11月26日 in Japanese; other languages keep the plain date.
function checkedDate(day) {
  const parts = /^(\d{4})-(\d{2})-(\d{2})$/.exec(day || '');
  return parts && siteLanguage === 'ja' ? `${parts[1]}年${Number(parts[2])}月${Number(parts[3])}日` : day;
}

const diningPlace = byId('dining-place');
const diningKind = byId('dining-kind');
const diningConcerns = byId('dining-concerns');
const diningSearch = byId('dining-search');
const diningQuery = byId('dining-query');
const placeChips = byId('dining-places');

const stations = ['田無駅周辺', 'ひばりヶ丘駅周辺', '保谷駅周辺', '東伏見駅周辺', '東久留米駅周辺', '武蔵境駅周辺', '花小金井駅周辺'];

function mapsUrl(section, params) {
  return 'https://www.google.com/maps/' + section + '/?' + new URLSearchParams({ api: '1', ...params });
}

function showSearch() {
  const place = diningPlace.value.trim().replace(/\s+/g, ' ');
  const checkedConcern = document.querySelector('#dining-concerns input:checked');
  const concern = checkedConcern ? checkedConcern.value : undefined;
  const query = [concern, diningKind.value, place].filter(Boolean).join(' ');
  diningSearch.href = mapsUrl('search', { query });
  diningQuery.textContent = t('検索する言葉：{0}', query);
  for (const chip of placeChips.children) chip.setAttribute('aria-pressed', String(chip.dataset.place === place));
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
  // (textContent = '' empties the box; replaceChildren is not available in older Android browsers.)
  placeChips.textContent = '';
  placeChips.append(...stations.map((name) => chip(name, t(name))), chip('', t('現在地の付近')));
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
