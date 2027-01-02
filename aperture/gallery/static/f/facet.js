/* SPDX-License-Identifier: MPL-2.0 · Copyright © 2026 lucya.systems — https://lucya.systems */
/* FACET — behaviour that CSS cannot do alone.
   Every effect here is a progressive enhancement: without this file the
   components still render and work; they just move less. */
(() => {
  const root = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');

  /* --i for every child of [data-stagger] */
  const stagger = (scope = document) => scope.querySelectorAll('[data-stagger]').forEach(g =>
    [...g.children].forEach((c, i) => c.style.setProperty('--i', i)));

  /* Glass sheen follows the pointer (rule 3). Writes --mx/--my in px. */
  const sheen = e => {
    const el = e.target.closest?.('.f-glass');
    if (!el) return;
    const r = el.getBoundingClientRect();
    el.style.setProperty('--mx', `${e.clientX - r.left}px`);
    el.style.setProperty('--my', `${e.clientY - r.top}px`);
  };

  /* Ripple from the press point on any .f-btn */
  const ripple = e => {
    const b = e.target.closest?.('.f-btn');
    if (!b || reduce.matches) return;
    const r = b.getBoundingClientRect(), d = Math.hypot(r.width, r.height) * 2;
    const s = document.createElement('span');
    s.className = 'f-ripple';
    Object.assign(s.style, { width: `${d}px`, height: `${d}px`, left: `${e.clientX - r.left}px`, top: `${e.clientY - r.top}px` });
    b.append(s);
    s.addEventListener('animationend', () => s.remove(), { once: true });
  };

  /* Sliding indicators: segmented controls and tabs */
  const place = (thumb, target, host) => {
    if (!thumb || !target) return;
    // offsets, not client rects: a window that opens scales up, and a rect
    // measured mid-animation put the thumb off by the scale until the next layout
    if (target.offsetParent === host) {
      thumb.style.setProperty('--x', `${target.offsetLeft}px`);
      thumb.style.setProperty('--w', `${target.offsetWidth}px`);
      return;
    }
    const a = host.getBoundingClientRect(), b = target.getBoundingClientRect();
    thumb.style.setProperty('--x', `${b.left - a.left}px`);
    thumb.style.setProperty('--w', `${b.width}px`);
  };
  const seg = s => place(s.querySelector('.f-seg__thumb'), s.querySelector('input:checked + label'), s);
  const tabs = t => place(t.querySelector('.f-tabs__ink'), t.querySelector('[aria-selected="true"]'), t);
  const layout = () => { document.querySelectorAll('.f-seg').forEach(seg); document.querySelectorAll('.f-tabs').forEach(tabs); };

  /* Count-up: <span data-count="1.84" data-decimals="2">0</span> */
  const fmt = (v, d) => v.toLocaleString(root.lang || 'de-DE', { minimumFractionDigits: d, maximumFractionDigits: d });
  const countUp = el => {
    const to = parseFloat(el.dataset.count), d = +(el.dataset.decimals || 0);
    if (reduce.matches) { el.textContent = fmt(to, d); return; }
    const t0 = performance.now(), dur = 1400;
    const step = t => {
      const p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 4);
      el.textContent = fmt(to * e, d);
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };

  /* Theme: light / dark / system, with a circular reveal from the toggle.
     <meta name="facet-theme" content="host"> means the host stores the
     choice (e.g. on an account): then this browser keeps no copy of its own. */
  const THEMES = ['system', 'light', 'dark'];
  const hostOwned = !!document.querySelector('meta[name="facet-theme"][content="host"]');
  const currentTheme = (storedOnly = false) => {
    let s = null;
    if (!hostOwned) try { s = localStorage.getItem('facet-theme'); } catch {}
    return storedOnly ? s : (s || root.dataset.theme || 'system');
  };
  const labelTheme = t => document.querySelectorAll('[data-theme-label]').forEach(n =>
    n.textContent = { system: 'System', light: 'Hell', dark: 'Dunkel' }[t] || 'System');
  const applyTheme = t => {
    if (t === 'system') delete root.dataset.theme; else root.dataset.theme = t;
    if (!hostOwned) try { localStorage.setItem('facet-theme', t); } catch {}
    labelTheme(t);
  };
  const setTheme = (t, from) => {
    if (!document.startViewTransition || reduce.matches || !from) return applyTheme(t);
    const r = from.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
    const end = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    document.startViewTransition(() => applyTheme(t)).ready.then(() =>
      root.animate({ clipPath: [`circle(0 at ${x}px ${y}px)`, `circle(${end}px at ${x}px ${y}px)`] },
        { duration: 650, easing: 'cubic-bezier(.16,1,.3,1)', pseudoElement: '::view-transition-new(root)' }));
  };

  /* Toasts: Facet.toast('Gespeichert') */
  const toast = (msg, { tone = 'ok', ms = 3200 } = {}) => {
    let host = document.querySelector('.f-toasts');
    if (!host) { host = document.createElement('div'); host.className = 'f-toasts'; host.setAttribute('role', 'status'); document.body.append(host); }
    const t = document.createElement('div');
    t.className = 'f-toast f-glass f-glass--hi';
    t.innerHTML = `<span class="f-status f-status--${tone}"></span><span></span><button class="f-btn f-btn--ghost f-btn--sm" aria-label="Schließen">✕</button>`;
    t.children[1].textContent = msg;
    const close = () => { t.classList.add('is-out'); t.addEventListener('animationend', () => t.remove(), { once: true }); };
    t.querySelector('button').onclick = close;
    host.append(t);
    setTimeout(close, ms);
  };

  /* Nova answers (1.8). Only .f-nova--live: a resting Nova behind a console
     never moves under glass. Pointer and scroll set a target; each frame eases
     towards it, so the layers glide and settle instead of jerking. The loop
     runs only while something is still moving, and only for a Nova in view.
       --nova-dx/-dy  parallax, -1..1 (CSS turns it into translate per depth) */
  const novas = new Map();
  const novaStill = () => reduce.matches || root.dataset.motion === 'reduced' ||
    root.dataset.wallpaper === 'off' || root.classList.contains('fx-lite');
  let novaFrame = 0, ptr = null;
  const clamp = (v, a = -1, b = 1) => Math.min(b, Math.max(a, v));
  const novaTick = () => {
    novaFrame = 0;
    const still = novaStill();
    let moving = false;
    novas.forEach((s, el) => {
      if (!s.seen && !s.x && !s.y) return;
      const r = el.getBoundingClientRect();
      const inside = !still && ptr && ptr.x >= r.left && ptr.x <= r.right && ptr.y >= r.top && ptr.y <= r.bottom;
      /* scroll: as the stage passes through the window, the front sinks behind */
      const sy = still ? 0 : clamp(((r.top + r.height / 2) - innerHeight / 2) / innerHeight);
      const tx = inside ? ((ptr.x - r.left) / r.width - .5) * 2 : 0;
      const ty = (inside ? ((ptr.y - r.top) / r.height - .5) * 1.4 : 0) + sy * .9;
      const k = still ? 1 : .075;
      s.x += (tx - s.x) * k; s.y += (ty - s.y) * k;
      if (Math.abs(tx - s.x) < .0008) s.x = tx;
      if (Math.abs(ty - s.y) < .0008) s.y = ty;
      if (s.x !== tx || s.y !== ty) moving = true;
      el.style.setProperty('--nova-dx', s.x.toFixed(4));
      el.style.setProperty('--nova-dy', s.y.toFixed(4));
    });
    if (moving) novaFrame = requestAnimationFrame(novaTick);
  };
  const novaKick = () => { if (!novaFrame && novas.size) novaFrame = requestAnimationFrame(novaTick); };
  const novaSeen = 'IntersectionObserver' in window && new IntersectionObserver(es => es.forEach(e => {
    const s = novas.get(e.target); if (s) { s.seen = e.isIntersecting; novaKick(); }
  }));
  const nova = (scope = document) => scope.querySelectorAll('.f-nova--live:not(.f-nova--fixed)').forEach(el => {
    if (novas.has(el) || !novaSeen) return;
    novas.set(el, { x: 0, y: 0, seen: false });
    novaSeen.observe(el);
  });

  /* Replay an entrance: Facet.replay(el) restarts every animation inside */
  /* 1.8: also the finished ones (they are no longer in getAnimations) and
     the pseudo-elements, so a Nova inside ignites again. */
  const replay = el => {
    el.classList.add('f-replay');
    void el.offsetWidth;
    el.classList.remove('f-replay');
  };

  const init = () => {
    /* Only a stored choice touches data-theme; otherwise whatever the host
       page (or the OS) decided stays in charge. */
    if (hostOwned) try { localStorage.removeItem('facet-theme'); } catch {}
    const stored = currentTheme(true);
    if (stored) applyTheme(stored); else labelTheme(currentTheme());
    stagger();
    layout();
    /* 1.10: what is open stays in sight where tabs or the rail are swiped */
    document.querySelectorAll('.f-topbar__tabs, .f-irail, .f-pills').forEach(line => {
      const on = line.querySelector('.is-on');
      if (on && line.scrollWidth > line.clientWidth) line.scrollLeft = on.offsetLeft - line.offsetLeft - (line.clientWidth - on.offsetWidth) / 2;
    });
    document.querySelectorAll('[data-count]').forEach(countUp);
    document.addEventListener('pointermove', sheen, { passive: true });
    nova();
    document.addEventListener('pointermove', e => { ptr = { x: e.clientX, y: e.clientY }; novaKick(); }, { passive: true });
    document.documentElement.addEventListener('pointerleave', () => { ptr = null; novaKick(); });
    addEventListener('scroll', novaKick, { passive: true });
    new MutationObserver(novaKick).observe(root, { attributes: true, attributeFilter: ['data-motion', 'data-wallpaper', 'class'] });
    reduce.addEventListener?.('change', novaKick);
    document.addEventListener('pointerdown', ripple);
    document.addEventListener('change', e => { const s = e.target.closest('.f-seg'); if (s) seg(s); });
    document.addEventListener('click', e => {
      const tab = e.target.closest('.f-tabs [role="tab"]');
      if (tab) { tab.parentElement.querySelectorAll('[role="tab"]').forEach(b => b.setAttribute('aria-selected', b === tab)); tabs(tab.parentElement); }
      const tg = e.target.closest('[data-theme-toggle]');
      if (tg) setTheme(THEMES[(THEMES.indexOf(currentTheme()) + 1) % 3], tg);
    });
    addEventListener('resize', layout, { passive: true });
    document.fonts?.ready.then(layout);
  };
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', init) : init();
  window.Facet = { toast, setTheme, replay, countUp, layout, stagger, nova };
})();
