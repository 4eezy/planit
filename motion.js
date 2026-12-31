// In TikTok, a tap on the badge gets nowhere: point at the way out.
if (document.documentElement.classList.contains('tiktok')) for (const b of document.querySelectorAll('.badge')) b.addEventListener('click', () => {
  const c = document.documentElement.classList;
  c.remove('nudge'); void document.body.offsetWidth; c.add('nudge');
});

// Load everything that shows at this width straight away, so nothing is blank on a fast scroll.
for (const i of document.querySelectorAll('img[loading=lazy]')) if (i.getClientRects().length) i.loading = 'eager';

// Gentle parallax: --s follows the scroll per section, --x/--y follow the mouse.
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const root = document.documentElement;
  const sections = [...document.querySelectorAll('[data-scroll]')];
  let queued = false, x = 0, y = 0, tx = 0, ty = 0;
  const clamp = v => Math.max(-1, Math.min(1, v));

  function scroll() {
    queued = false;
    const h = innerHeight, boxes = sections.map(s => s.getBoundingClientRect());
    boxes.forEach((b, i) => {
      if (b.bottom < -100 || b.top > h + 100) return;
      // the hero rests at 0 when the page is at the top
      const v = i ? (b.top + b.height / 2 - h / 2) / ((h + b.height) / 2) : b.top / b.height;
      sections[i].style.setProperty('--s', clamp(v).toFixed(4));
    });
  }
  const ask = () => { if (!queued) { queued = true; requestAnimationFrame(scroll); } };
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', ask);
  scroll();

  if (!matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  let running = false;
  function ease() {
    x += (tx - x) * .08; y += (ty - y) * .08;
    root.style.setProperty('--x', x.toFixed(4)); root.style.setProperty('--y', y.toFixed(4));
    running = Math.abs(tx - x) + Math.abs(ty - y) > .002;
    if (running) requestAnimationFrame(ease);
  }
  addEventListener('pointermove', e => {
    tx = e.clientX / innerWidth * 2 - 1; ty = e.clientY / innerHeight * 2 - 1;
    if (!running) { running = true; requestAnimationFrame(ease); }
  }, { passive: true });
})();
