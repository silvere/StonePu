// 石谱 · 筛选 + 搜索 + lightbox（无依赖）
(function () {
  const grid = document.getElementById('grid');
  const search = document.getElementById('search');
  const empty = document.getElementById('empty');
  const countbar = document.getElementById('countbar');
  const filters = document.getElementById('filters');
  if (!grid) return;

  const cards = [...grid.querySelectorAll('.card')];
  let curFilter = 'all';

  function apply() {
    const q = search ? search.value.trim().toLowerCase() : '';
    let shown = 0;
    cards.forEach((c) => {
      const cat = c.dataset.cat;
      const play = +c.dataset.play || 0;
      const hay = (
        (c.dataset.name || '') +
        ' ' +
        (c.dataset.origin || '') +
        ' ' +
        (c.dataset.sub || '') +
        ' ' +
        (c.dataset.aliases || '')
      ).toLowerCase();
      let ok = true;
      if (curFilter === 'play5') ok = play >= 4;
      else if (curFilter !== 'all') ok = cat === curFilter;
      if (ok && q) ok = hay.includes(q);
      c.style.display = ok ? '' : 'none';
      if (ok) shown++;
    });
    if (empty) empty.style.display = shown ? 'none' : 'block';
    if (countbar) countbar.textContent = '共显示 ' + shown + ' 种';
  }

  if (search) search.addEventListener('input', apply);
  if (filters) {
    filters.addEventListener('click', (e) => {
      const b = e.target.closest('.filt');
      if (!b) return;
      filters.querySelectorAll('.filt').forEach((x) => x.classList.remove('active'));
      b.classList.add('active');
      curFilter = b.dataset.f;
      apply();
    });
  }

  // Lightbox
  const lb = document.getElementById('lightbox');
  const lbimg = document.getElementById('lbimg');
  if (lb && lbimg) {
    grid.addEventListener('click', (e) => {
      const img = e.target.closest('img');
      if (!img) return;
      e.preventDefault();
      lbimg.src = img.src;
      lb.classList.add('on');
    });
    lb.addEventListener('click', () => lb.classList.remove('on'));
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') lb.classList.remove('on');
    });
  }

  apply();
})();
