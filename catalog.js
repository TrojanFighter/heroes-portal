const controls = document.querySelector('#controls');
const tabs = [...controls.querySelectorAll('[data-kind]')];
const search = controls.querySelector('input[type=search]');
const topics = [...controls.querySelectorAll('input[type=checkbox]')];
const rows = [...document.querySelectorAll('[data-section]')];
function update() {
  const kind = tabs.find(t => t.getAttribute('aria-pressed') === 'true').dataset.kind;
  const chosen = topics.filter(t => t.checked).map(t => t.value);
  const words = search.value.trim().toLowerCase().split(/\s+/);
  let count = 0;
  for (const row of rows) {
    const tags = [...row.querySelectorAll('small')].map(tag => tag.textContent);
    row.hidden = (kind && row.dataset.section !== kind) ||
      !chosen.every(t => tags.includes(t)) ||
      !words.every(w => row.textContent.toLowerCase().includes(w));
    if (!row.hidden) count++;
  }
  // Remember the filters in this history entry so Back returns to the same list.
  history.replaceState({kind, chosen, search: search.value}, '');
  controls.querySelector('output').textContent = count ? '找到 ' + count + ' 篇' : '没有匹配的选读，试着少选一个条件。';
}
tabs.forEach(tab => tab.onclick = () => {
  tabs.forEach(t => t.setAttribute('aria-pressed', String(t === tab)));
  update();
});
controls.oninput = update;
controls.querySelector('#reset').onclick = () => {
  topics.forEach(t => t.checked = false);
  search.value = '';
  tabs[0].click();
};
function restore() {
  const saved = history.state || {kind: '', chosen: [], search: ''};
  tabs.forEach(t => t.setAttribute('aria-pressed', String(t.dataset.kind === saved.kind)));
  topics.forEach(t => t.checked = saved.chosen.includes(t.value));
  search.value = saved.search;
  update();
}
restore();
// Browsers may restore form fields on their own after this script has run.
addEventListener('pageshow', restore);
controls.hidden = false;
