const toggle = document.querySelector('.menu-toggle');
const nav = document.querySelector('#main-nav');
if (toggle && nav) {
  toggle.hidden = false;
  document.documentElement.classList.add('js');
  toggle.addEventListener('click', () => {
    const expanded = toggle.getAttribute('aria-expanded') === 'true';
    toggle.setAttribute('aria-expanded', String(!expanded));
    nav.classList.toggle('open', !expanded);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
      toggle.setAttribute('aria-expanded', 'false');
      nav.classList.remove('open');
      toggle.focus();
    }
  });
}
const filters = document.querySelector('.filters');
if (filters) {
  filters.hidden = false;
  filters.addEventListener('click', event => {
    const button = event.target.closest('button[data-filter]');
    if (!button) return;
    filters.querySelectorAll('button').forEach(item => {
      item.classList.toggle('active', item === button);
      item.setAttribute('aria-pressed', String(item === button));
    });
    let visible = 0;
    document.querySelectorAll('.news-item').forEach(item => {
      item.hidden = button.dataset.filter !== 'all' && item.dataset.category !== button.dataset.filter;
      if (!item.hidden) visible += 1;
    });
    document.querySelector('.filter-status').textContent = `${visible} ${visible === 1 ? 'post' : 'posts'} shown`;
  });
}
document.querySelectorAll('.catalogue').forEach(catalogue => {
  const controls = catalogue.querySelector('.catalogue-controls');
  const input = catalogue.querySelector('[data-search]');
  const select = catalogue.querySelector('[data-year-filter]');
  const status = catalogue.querySelector('.catalogue-status');
  if (!controls || !input || !select || !status) return;
  controls.hidden = false;
  status.hidden = false;
  const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const update = () => {
    const query = normalize(input.value.trim());
    let count = 0;
    catalogue.querySelectorAll('.catalogue-item').forEach(item => {
      item.hidden = !(normalize(item.textContent).includes(query) && (select.value === 'all' || item.dataset.year === select.value));
      if (!item.hidden) count += 1;
    });
    catalogue.querySelectorAll('.catalogue-year').forEach(section => {
      section.hidden = !section.querySelector('.catalogue-item:not([hidden])');
    });
    catalogue.querySelector('.year-jumps').hidden = Boolean(query) || select.value !== 'all';
    status.textContent = `${count} ${count === 1 ? 'entry' : 'entries'} shown`;
  };
  input.addEventListener('input', update);
  select.addEventListener('change', update);
  update();
});
