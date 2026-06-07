// 石谱 · 全站搜索（Hugo JSON + Fuse.js 懒加载 + 键盘快捷键）
(function () {
  const trigger = document.getElementById('search-trigger');
  const modal = document.getElementById('search-modal');
  const closeBtn = document.getElementById('search-close');
  const overlay = modal && modal.querySelector('.search-modal-overlay');
  const input = document.getElementById('search-input');
  const resultsBox = document.getElementById('search-results');
  if (!trigger || !modal || !input || !resultsBox) return;

  let fuse = null;
  let dataLoaded = false;
  let currentResults = [];
  let activeIndex = -1;

  const KIND_ORDER = ['石头', '专题', '行情快讯', '博物馆藏品', '打假识假'];
  const KIND_ICON = {
    石头: '◇',
    专题: '☷',
    行情快讯: '✦',
    博物馆藏品: '❖',
    打假识假: '⚠',
  };

  async function ensureLoaded() {
    if (dataLoaded) return;
    // 1. 懒加载 Fuse.js
    if (!window.Fuse) {
      await new Promise((resolve, reject) => {
        const s = document.createElement('script');
        s.src = 'https://cdn.jsdelivr.net/npm/fuse.js@7.0.0/dist/fuse.min.js';
        s.onload = resolve;
        s.onerror = reject;
        document.head.appendChild(s);
      });
    }
    // 2. 拉索引（兼容 GitHub Pages 子路径部署）
    const base = (window.STONEPU_BASE || '/').replace(/\/+$/, '/') || '/';
    const res = await fetch(base + 'index.json');
    const data = await res.json();
    fuse = new window.Fuse(data.items || [], {
      keys: [
        { name: 'title', weight: 3 },
        { name: 'aliases', weight: 2 },
        { name: 'origin', weight: 1.5 },
        { name: 'category', weight: 1.5 },
        { name: 'subcategory', weight: 1 },
        { name: 'summary', weight: 0.8 },
      ],
      threshold: 0.4,
      ignoreLocation: true,
      includeScore: true,
      minMatchCharLength: 1,
    });
    dataLoaded = true;
  }

  function open() {
    modal.hidden = false;
    document.body.style.overflow = 'hidden';
    requestAnimationFrame(() => {
      modal.classList.add('on');
      input.focus();
    });
    ensureLoaded().catch(() => {
      resultsBox.innerHTML = '<div class="search-empty">索引加载失败，请刷新重试</div>';
    });
  }
  function close() {
    modal.classList.remove('on');
    document.body.style.overflow = '';
    setTimeout(() => { modal.hidden = true; }, 200);
  }

  trigger.addEventListener('click', open);
  closeBtn && closeBtn.addEventListener('click', close);
  overlay && overlay.addEventListener('click', close);

  // 键盘快捷键：/ 打开 · ESC 关闭 · ←→ 翻详情页 · ↑↓ 选择结果
  document.addEventListener('keydown', (e) => {
    const tag = (e.target.tagName || '').toLowerCase();
    const isTyping = tag === 'input' || tag === 'textarea' || e.target.isContentEditable;

    if (e.key === '/' && !isTyping) {
      e.preventDefault();
      open();
      return;
    }
    if (e.key === 'Escape') {
      if (!modal.hidden) close();
      return;
    }

    if (!modal.hidden) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (!currentResults.length) return;
        activeIndex += e.key === 'ArrowDown' ? 1 : -1;
        if (activeIndex < 0) activeIndex = currentResults.length - 1;
        if (activeIndex >= currentResults.length) activeIndex = 0;
        renderActive();
      } else if (e.key === 'Enter') {
        if (activeIndex >= 0 && currentResults[activeIndex]) {
          window.location.href = currentResults[activeIndex].url;
        }
      }
      return;
    }

    // 详情页快捷键 ← →
    if (!isTyping && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) {
      const link = document.querySelector(
        e.key === 'ArrowLeft' ? '.pager-prev' : '.pager-next'
      );
      if (link && link.href) {
        e.preventDefault();
        window.location.href = link.href;
      }
    }
  });

  // 示例查询
  resultsBox.addEventListener('click', (e) => {
    const a = e.target.closest('a[data-query]');
    if (!a) return;
    e.preventDefault();
    input.value = a.dataset.query;
    runSearch(input.value);
  });

  function renderActive() {
    const items = resultsBox.querySelectorAll('.search-item');
    items.forEach((el, i) => el.classList.toggle('active', i === activeIndex));
    const active = items[activeIndex];
    if (active) active.scrollIntoView({ block: 'nearest' });
  }

  function runSearch(q) {
    if (!fuse) return;
    q = (q || '').trim();
    if (!q) {
      resultsBox.innerHTML = `<div class="search-hint">
        <p>试试搜索：<a href="#" data-query="和田玉">和田玉</a> · <a href="#" data-query="鸽血红">鸽血红</a> · <a href="#" data-query="种水">种水</a> · <a href="#" data-query="凉山">凉山</a></p>
        <p class="search-hint-meta">↑↓ 选择 · ↵ 跳转 · ESC 关闭</p>
      </div>`;
      currentResults = [];
      activeIndex = -1;
      return;
    }
    const matches = fuse.search(q, { limit: 30 }).map((m) => m.item);
    currentResults = matches.slice(0, 24);
    activeIndex = currentResults.length ? 0 : -1;

    if (!currentResults.length) {
      resultsBox.innerHTML = `<div class="search-empty">没有找到与「${esc(q)}」相关的内容</div>`;
      return;
    }

    // 按 kind 分组
    const groups = {};
    currentResults.forEach((item) => {
      const k = item.kind || '其他';
      (groups[k] = groups[k] || []).push(item);
    });

    let html = '';
    let idx = 0;
    KIND_ORDER.concat(Object.keys(groups).filter((k) => !KIND_ORDER.includes(k))).forEach((k) => {
      if (!groups[k]) return;
      html += `<div class="search-group"><div class="search-group-head">${KIND_ICON[k] || '·'} ${k} <span>(${groups[k].length})</span></div>`;
      groups[k].forEach((item) => {
        const cat = item.category ? `<span class="search-item-cat">${esc(item.category)}</span>` : '';
        const sub = item.subcategory ? ` / ${esc(item.subcategory)}` : '';
        const meta = item.origin ? `<span class="search-item-origin">${esc(item.origin).slice(0, 36)}</span>` : '';
        html += `<a class="search-item" data-idx="${idx}" href="${item.url}">
          <div class="search-item-top">
            <span class="search-item-title">${hl(item.title, q)}</span>
            ${cat}${sub ? `<span class="search-item-sub">${sub}</span>` : ''}
          </div>
          <div class="search-item-summary">${hl((item.summary || '').replace(/<[^>]+>/g, ''), q)}</div>
          ${meta}
        </a>`;
        idx++;
      });
      html += '</div>';
    });
    resultsBox.innerHTML = html;
    renderActive();

    // 鼠标 hover 改变 activeIndex
    resultsBox.querySelectorAll('.search-item').forEach((el) => {
      el.addEventListener('mouseenter', () => {
        activeIndex = parseInt(el.dataset.idx, 10);
        renderActive();
      });
    });
  }

  input.addEventListener('input', () => runSearch(input.value));

  function esc(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }
  function hl(text, q) {
    text = esc(text);
    if (!q) return text;
    const safe = q.replace(/[-/\\^$*+?.()|[\]{}]/g, '\\$&');
    return text.replace(new RegExp(safe, 'gi'), (m) => `<mark>${m}</mark>`);
  }
})();
