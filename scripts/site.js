{
  // コードのコピー
  for (const btn of document.querySelectorAll('.code .copy')) {
    btn.addEventListener('click', async () => {
      const code = btn.closest('.code').querySelector('code').innerText;
      try {
        await navigator.clipboard.writeText(code);
        btn.textContent = 'コピーしました';
      } catch {
        btn.textContent = 'コピーできませんでした';
      }
      setTimeout(() => { btn.textContent = 'コピー'; }, 1600);
    });
  }

  // 目次: 今読んでいる区分を示す
  const links = new Map([...document.querySelectorAll('.toc a')].map(a => [a.getAttribute('href').slice(1), a]));
  if (links.size && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => {
      for (const e of entries) {
        if (!e.isIntersecting) continue;
        for (const a of links.values()) a.removeAttribute('aria-current');
        links.get(e.target.id)?.setAttribute('aria-current', 'true');
      }
    }, { rootMargin: '-20% 0px -70% 0px' });
    for (const id of links.keys()) {
      const el = document.getElementById(id);
      if (el) io.observe(el);
    }
  }

  // 用語の説明が画面の右端からはみ出さないようにずらす
  const place = t => {
    const tip = t.querySelector('.tip');
    if (!tip) return;
    tip.style.left = '0px';
    const r = tip.getBoundingClientRect();
    const over = r.right - (document.documentElement.clientWidth - 8);
    if (over > 0) tip.style.left = (-over) + 'px';
  };
  for (const t of document.querySelectorAll('.term')) {
    t.addEventListener('mouseenter', () => place(t));
    t.addEventListener('focus', () => place(t));
  }

  // 読み進めた量
  const bar = document.createElement('div');
  bar.className = 'bar';
  if (document.body.classList.contains('is-article')) {
    document.body.append(bar);
    const update = () => {
      const h = document.documentElement;
      const r = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight);
      bar.style.width = (Math.min(1, r) * 100).toFixed(1) + '%';
    };
    addEventListener('scroll', update, { passive: true });
    update();
  }
}
