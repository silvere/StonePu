// 石谱 · 筛选 + 搜索 + lightbox（无依赖）

// ── 全局 lightbox ──────────────────────────────────────────
const _lb = document.getElementById('lightbox');
const _lbimg = document.getElementById('lbimg');
function openLightbox(src) {
  if (!_lb || !_lbimg) return;
  _lbimg.src = src;
  _lb.classList.add('on');
}
if (_lb) {
  _lb.addEventListener('click', () => _lb.classList.remove('on'));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') _lb.classList.remove('on');
  });
}

// ── 列表页：筛选 + 搜索 ────────────────────────────────────
(function () {
  const grid = document.getElementById('grid');
  if (!grid) return;

  const search = document.getElementById('search');
  const empty = document.getElementById('empty');
  const countbar = document.getElementById('countbar');
  const filters = document.getElementById('filters');
  const cards = [...grid.querySelectorAll('.card')];
  let curFilter = 'all';

  function apply() {
    const q = search ? search.value.trim().toLowerCase() : '';
    let shown = 0;
    cards.forEach((c) => {
      const cat = c.dataset.cat;
      const play = +c.dataset.play || 0;
      const hay = (
        (c.dataset.name || '') + ' ' +
        (c.dataset.origin || '') + ' ' +
        (c.dataset.sub || '') + ' ' +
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

  // 列表页 lightbox（点击卡片图片）
  grid.addEventListener('click', (e) => {
    const img = e.target.closest('.card-media img');
    if (!img) return;
    e.preventDefault();
    openLightbox(img.src);
  });

  apply();
})();

// ── 详情页：图库缩略图切换 + lightbox ─────────────────────
(function () {
  const mainImg = document.querySelector('.gallery-main img');
  if (!mainImg) return;

  const labelEl = document.querySelector('.gallery-label');
  const thumbs = document.querySelectorAll('.gallery-thumb');

  thumbs.forEach((thumb) => {
    thumb.addEventListener('click', function () {
      const src = this.dataset.src;
      const label = this.dataset.label || '';
      mainImg.src = src;
      if (labelEl) labelEl.textContent = label;
      thumbs.forEach((t) => t.classList.remove('active'));
      this.classList.add('active');
    });
  });

  // 点击主图放大
  document.querySelector('.gallery-main')?.addEventListener('click', () => {
    openLightbox(mainImg.src);
  });
})();

// ── 回到顶部按钮 ──────────────────────────────────────────
(function () {
  const btn = document.getElementById('back-to-top');
  if (!btn) return;
  const toggle = () => {
    if (window.scrollY > 600) btn.classList.add('on');
    else btn.classList.remove('on');
  };
  window.addEventListener('scroll', toggle, { passive: true });
  btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  toggle();
})();

// ── TOC 滚动高亮 ──────────────────────────────────────────
(function () {
  const toc = document.querySelector('.toc-sticky, .toc-floating');
  if (!toc) return;
  const links = [...toc.querySelectorAll('a[href^="#"]')];
  if (!links.length) return;
  const ids = links.map((a) => a.getAttribute('href').slice(1));
  const targets = ids.map((id) => document.getElementById(id)).filter(Boolean);
  if (!targets.length) return;

  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          const id = entry.target.id;
          links.forEach((a) => a.classList.toggle('toc-active', a.getAttribute('href') === '#' + id));
        }
      });
    },
    { rootMargin: '-30% 0px -55% 0px', threshold: 0 }
  );
  targets.forEach((el) => io.observe(el));
})();

// ── 移动端汉堡菜单 ────────────────────────────────────────
(function () {
  const btn = document.getElementById('nav-toggle');
  const nav = document.getElementById('site-nav');
  if (!btn || !nav) return;
  btn.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
})();
