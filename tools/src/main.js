// Homepage motion and calendar. Added by build.py after the page is saved.
{
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const all = (s, el = document) => [...el.querySelectorAll(s)];

  // 1. Headline word: goes through the list once, then rests on "local"
  const word = document.querySelector('.frSwap>span');
  if (!still) {
    const words = ['roofing', 'restaurant', 'landscaping', 'salon', 'plumbing', 'local'];
    const next = async () => {
      if (document.hidden) return setTimeout(next, 1000);
      const out = word.animate({ transform: ['none', 'translateY(-115%)'] }, { duration: 300, easing: 'ease-in', fill: 'forwards' });
      await out.finished;
      const box = word.parentElement, wide = box.offsetWidth;
      word.textContent = words.shift();
      box.animate({ width: [`${wide}px`, `${box.offsetWidth}px`] }, { duration: 480, easing: 'cubic-bezier(.16,1,.3,1)' });
      out.cancel();
      word.animate({ transform: ['translateY(115%)', 'none'] }, { duration: 480, easing: 'cubic-bezier(.16,1,.3,1)' });
      if (words.length) setTimeout(next, 1900);
    };
    setTimeout(next, 1900);

    // 2a. Marker swipe
    const seen = new IntersectionObserver(list => list.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('on'); seen.unobserve(e.target); }
    }), { rootMargin: '0px 0px -22% 0px' });
    all('.frMark').forEach(m => { m.classList.add('wait'); seen.observe(m); });

    // 2b. Sentence split into words; 3. steps
    const title = document.querySelector('.frLit');
    const walk = document.createTreeWalker(title, NodeFilter.SHOW_TEXT), texts = [];
    while (walk.nextNode()) texts.push(walk.currentNode);
    texts.forEach(n => n.replaceWith(...n.textContent.split(/(\s+)/).filter(Boolean).map(t => {
      if (!t.trim()) return ' ';
      const s = document.createElement('span'); s.className = 'w'; s.textContent = t; return s;
    })));
    const lit = all('.w', title);
    const rows = all('#process .frStepRow'), box = rows[0].parentElement;
    box.classList.add('live');
    const puz = document.querySelector('.puz'), stage = puz.firstElementChild, tags = all('.tag', puz), logo = puz.querySelector('.puzLogo');
    let wide = [], pad = 14;
    const size = () => {
      tags.forEach(t => { t.style.width = t.style.paddingLeft = t.style.paddingRight = ''; t.style.overflow = 'hidden'; });
      wide = tags.map(t => t.offsetWidth); pad = parseFloat(getComputedStyle(tags[0]).paddingLeft);
    };
    size(); document.fonts.ready.then(() => { size(); draw(); });
    const clamp = n => Math.max(0, Math.min(1, n));
    const draw = () => {
      const h = innerHeight;
      // The stage holds still while the words light up, the icons appear, and then they group into the logo
      const w = puz.getBoundingClientRect(), hold = parseFloat(getComputedStyle(stage).top), extra = w.height - stage.offsetHeight;
      const from = h * .62, go = (from - w.top) / (from - hold + extra);
      lit.forEach((s, i) => s.classList.toggle('on', i < go / .58 * lit.length));
      const g = clamp((go - .66) / .28), W = stage.offsetWidth, H = stage.offsetHeight;
      tags.forEach((tag, i) => {
        const show = clamp((go - .08 - i * .055) / .06);
        const t = clamp((g - i * .025) / .62), e = t * t * (3 - 2 * t), shut = clamp(t / .45);
        tag.style.transform = `translate(-50%,-50%) translate(${(W * .5 - tag.offsetLeft) * e}px,${(H * .86 - tag.offsetTop) * e}px) scale(${(.6 + .4 * show) * (1 - .25 * e)})`;
        tag.style.opacity = show * (1 - clamp((g - .68) / .14));
        tag.style.width = `${wide[i] - (wide[i] - tag.offsetHeight) * shut}px`;
        tag.style.paddingLeft = `${pad + ((tag.offsetHeight - 22) / 2 - pad) * shut}px`;
        tag.style.paddingRight = `${pad * (1 - shut)}px`;
        tag.lastElementChild.style.opacity = 1 - clamp(shut * 2);
      });
      const l = clamp((g - .64) / .3);
      logo.style.opacity = l; logo.style.transform = `scale(${.5 + .5 * l * (2 - l)})`;
      const b = box.getBoundingClientRect(), phone = innerWidth <= 760;
      const p = (h * .8 - b.top) / (h * .4) * rows.length;
      rows.forEach((r, i) => {
        const at = phone ? (h * .66 - b.top - r.offsetTop + rows[0].offsetTop) / r.offsetHeight : p - i;
        r.style.setProperty('--f', clamp(at));
        r.classList.toggle('on', at > 0);
      });
    };
    addEventListener('scroll', draw, { passive: true });
    addEventListener('resize', () => { size(); draw(); });
    draw();
  }

  else document.querySelector('.puz').classList.add('still');

  // 6. Services: take turns until someone picks one
  {
    const rows = all('.svList li'), scenes = all('.sv'), more = document.querySelector('.svGo'), side = document.querySelector('.svWrap');
    const links = scenes.map(() => ['See Your New Homepage for Free', '#contact']);
    let now = 0, chosen = -1, timer = 0, picked = still, over = false, live = false;
    // Just long enough to read each line: 2.6 to 3.9 seconds
    const times = rows.map(r => Math.min(3900, 2300 + r.querySelector('p').textContent.split(' ').length * 75));
    const wait = () => {
      clearTimeout(timer); rows.forEach(r => r.classList.remove('timed'));
      if (picked || over || !live) return;
      rows[now].style.setProperty('--t', times[now] + 'ms'); rows[now].offsetWidth; rows[now].classList.add('timed');
      timer = setTimeout(() => show((now + 1) % rows.length), times[now]);
    };
    const show = to => {
      now = to;
      rows.forEach((r, i) => {
        r.classList.toggle('on', i === to); r.querySelector('button').setAttribute('aria-pressed', i === to);
        scenes[i].classList.toggle('on', i === to); scenes[i].classList.toggle('go', i === to && !still);
      });
      more.firstElementChild.textContent = links[to][0]; more.setAttribute('href', links[to][1]);
      wait();
    };
    // On phones the open row's line sits between the picture and the buttons. Leave room for the longest one so nothing moves.
    const list = rows[0].parentNode;
    let wide = 0;
    const hold = () => {
      if (innerWidth === wide) return;
      wide = innerWidth;
      list.style.setProperty('--line', Math.max(...rows.map(r => r.querySelector('p').offsetHeight)) + 'px');
    };
    addEventListener('resize', hold);
    document.fonts.ready.then(() => { wide = 0; hold(); });
    // First tap picks a service, a second tap on the same one opens its page
    rows.forEach((r, i) => r.addEventListener('click', e => {
      if (e.target.closest('.svMore')) return;
      if (chosen === i) return r.querySelector('.svMore').click();
      picked = true; chosen = i; show(i);
    }));
    side.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { over = true; wait(); } });
    side.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { over = false; wait(); } });
    // The menu's service links open the matching one
    document.addEventListener('click', e => {
      const a = e.target.closest('a[href^="#svc-"]'), i = a ? rows.findIndex(r => '#' + r.id === a.getAttribute('href')) : -1;
      if (i >= 0) { picked = true; chosen = i; show(i); }
    }, true);
    new IntersectionObserver(l => { live = l[l.length - 1].isIntersecting; wait(); }, { threshold: .2 }).observe(side);
    show(0);
  }

  // 5. Rows that drift by. The browser's own animation moves them, so they stay smooth on phones; a finger can drag them.
  if (!still) all('.frLane').forEach(lane => {
    // Two reviews fit side by side on a big screen; more of them, or a phone, sets the row moving
    if (lane.classList.contains('rvLane') && lane.scrollWidth <= lane.clientWidth) return lane.classList.add('rest');
    const track = document.createElement('div'); track.className = 'frTrack';
    const items = [...lane.children];
    track.append(...items); lane.append(track); lane.classList.add('moves');
    for (let i = 0; i < 2; i++) items.forEach(t => { const c = t.cloneNode(true); c.setAttribute('aria-hidden', 'true'); track.append(c); });
    const SPEED = 34; // pixels a second
    let run, size = 0, drag = null, seen = true, over = false;
    const set = () => { if (seen && !drag && !over) run.play(); else run.pause(); };
    const start = () => {
      const next = track.children[items.length].getBoundingClientRect().left - items[0].getBoundingClientRect().left;
      if (!next || next === size) return;
      const part = run ? (run.currentTime / (size / SPEED * 1000)) % 1 : 0;
      size = next; run?.cancel();
      run = track.animate({ transform: ['translate3d(0,0,0)', `translate3d(${-size}px,0,0)`] }, { duration: size / SPEED * 1000, iterations: Infinity });
      run.currentTime = part * size / SPEED * 1000;
      set();
    };
    start(); addEventListener('resize', start);
    new IntersectionObserver(l => { seen = l[l.length - 1].isIntersecting; set(); }).observe(lane);
    lane.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { over = true; set(); } });
    lane.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { over = false; set(); } });
    lane.addEventListener('pointerdown', e => { drag = { x: e.clientX, at: run.currentTime }; lane.setPointerCapture(e.pointerId); set(); });
    lane.addEventListener('pointermove', e => {
      if (!drag) return;
      const all = size / SPEED * 1000;
      run.currentTime = ((drag.at - (e.clientX - drag.x) / SPEED * 1000) % all + all) % all;
    });
    for (const type of ['pointerup', 'pointercancel']) lane.addEventListener(type, () => { drag = null; set(); });
  });

  // 4. Booking calendar: loads as visitors get close to it, so it doesn't slow the page down
  const cal = document.querySelector('.bkCal'), CAL = 'https://calendly.com';
  new IntersectionObserver((l, io) => {
    if (!l.some(e => e.isIntersecting)) return;
    io.disconnect();
    const f = document.createElement('iframe');
    f.title = 'Pick a time for a free 30-minute call';
    f.src = `${cal.dataset.url}?embed_domain=${location.hostname}&embed_type=Inline&hide_event_type_details=1`;
    addEventListener('message', e => {
      if (e.origin !== CAL || e.source !== f.contentWindow || !e.data || e.data.event !== 'calendly.page_height') return;
      const h = parseInt(e.data.payload && e.data.payload.height, 10);
      if (h > 300 && h < 3000) f.style.height = h + 'px';
    });
    cal.append(f);
  }, { rootMargin: '900px 0px' }).observe(cal);
}
// Arriving from another page: land on the right section once everything has its final height
(() => {
  let touched = false;
  ['touchstart', 'wheel', 'keydown'].forEach((e) => addEventListener(e, () => { touched = true; }, { once: true, passive: true }));
  const land = () => {
    const el = !touched && location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    if (el) el.scrollIntoView({ block: 'start', behavior: 'instant' });
  };
  addEventListener('load', () => { land(); setTimeout(land, 400); setTimeout(land, 1200); });
})();
if (location.hash === '#work') location.replace('/work'); // old links to the work section
