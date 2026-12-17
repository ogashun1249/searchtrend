{
  const en = document.documentElement.lang === 'en';
  const L = en ? { copy: 'Copy', done: 'Copied', fail: 'Could not copy' }
               : { copy: 'コピー', done: 'コピーしました', fail: 'コピーできませんでした' };

  // コードのコピー
  for (const btn of document.querySelectorAll('.code .copy')) {
    btn.addEventListener('click', async () => {
      const code = btn.closest('.code').querySelector('code').innerText;
      try {
        await navigator.clipboard.writeText(code);
        btn.textContent = L.done;
      } catch {
        btn.textContent = L.fail;
      }
      setTimeout(() => { btn.textContent = L.copy; }, 1600);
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

  // 次回の更新予定: ビルドした後に日付が過ぎていても、表示する時点の次の実行日（日本時間）に直す
  const wdJa = '日月火水木金土', wdEn = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  const mon = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  for (const el of document.querySelectorAll('[data-next-up]')) {
    const rule = el.dataset.days, hour = Number(el.dataset.hour || 8);
    const now = Date.now();
    // 日本時間の「今日」を UTC の日付として扱う
    const j = new Date(now + 9 * 3600e3);
    for (let i = 0; i < 40; i++) {
      const d = new Date(Date.UTC(j.getUTCFullYear(), j.getUTCMonth(), j.getUTCDate() + i));
      const day = d.getUTCDate();
      const ok = rule === 'odd' ? day % 2 === 1 : rule === 'even' ? day % 2 === 0 : true;
      const at = d.getTime() + (hour - 9) * 3600e3; // 日本時間 hour:00 の UTC 時刻
      if (!ok || at <= now) continue;
      const t = el.querySelector('time');
      t.setAttribute('datetime', new Date(at).toISOString());
      t.textContent = en
        ? `${wdEn[d.getUTCDay()]}, ${mon[d.getUTCMonth()]} ${day}, around ${hour}:00 JST`
        : `${d.getUTCMonth() + 1}月${day}日（${wdJa[d.getUTCDay()]}）${hour}:00ごろ`;
      break;
    }
  }
}
