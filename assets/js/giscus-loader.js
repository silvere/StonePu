// Giscus 懒加载：滚动到评论区附近才注入 script，省首屏请求
(function () {
  const container = document.getElementById('giscus-container');
  if (!container || !container.dataset.repoId) return;

  let loaded = false;
  function load() {
    if (loaded) return;
    loaded = true;
    const s = document.createElement('script');
    s.src = 'https://giscus.app/client.js';
    s.crossOrigin = 'anonymous';
    s.async = true;
    // 把容器上所有 data-* 属性转移到 script 标签
    [
      'data-repo', 'data-repo-id', 'data-category', 'data-category-id',
      'data-mapping', 'data-strict', 'data-reactions-enabled',
      'data-emit-metadata', 'data-input-position', 'data-theme', 'data-lang',
    ].forEach((attr) => {
      const v = container.getAttribute(attr);
      if (v != null) s.setAttribute(attr, v);
    });
    s.setAttribute('data-loading', 'lazy');
    container.appendChild(s);
  }

  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            load();
            io.disconnect();
          }
        });
      },
      { rootMargin: '400px' }
    );
    io.observe(container);
  } else {
    load();
  }
})();
