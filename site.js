// The rug is as long as the page and scrolls with it. It weaves in on load, its loose end
// stays at the bottom of the screen, and it is whole at the end of the page.
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const beside = matchMedia('(min-width: 905px)');   // otherwise it lies sideways above the text
  const { w: W, h: ROWS, step, panels, order, colors, knots } = window.RUG;
  const rug = document.querySelector('.rug');
  const canvas = rug.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  // knots are stored as the left half of each row
  const half = (W + 1) / 2, keys = Object.keys(colors);
  const rgb = keys.map(k => parseInt(colors[k].slice(1), 16)).map(n => [n >> 16, n >> 8 & 255, n & 255]);
  const code = Object.fromEntries(keys.map((k, i) => [k, i]));
  const source = new Uint8Array(W * ROWS);
  for (let y = 0; y < ROWS; y++) for (let x = 0; x < W; x++) {
    source[y * W + x] = code[knots[y * half + (x < half ? x : W - 1 - x)]];
  }
  const paint = Uint32Array.from(rgb, ([r, g, b]) => (0xff000000 | b << 16 | g << 8 | r) >>> 0);

  // fixed randomness, so the rug frays the same way every time
  let seed = 7;
  const random = () => {
    seed = seed + 0x6D2B79F5 | 0;
    let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
  const pick = list => list[Math.floor(random() * list.length)];
  // each thread has its own loose length and slip
  const slip = new Int8Array(W), cut = new Float32Array(W);
  for (let x = 0; x < W;) {
    const n = pick([1, 2, 3, 5, 8, 13]), s = pick([0, 0, 0, 0, 3, -4, 7, -9, 14]), c = .62 + .38 * random();
    for (let i = x; i < Math.min(W, x + n); i++) { slip[i] = s; cut[i] = c; }
    x += n;
  }
  const wear = Float32Array.from({ length: W * ROWS }, () => random() ** (1 / .7) * .33);

  // lay whole panels end to end until the rug is as close as it gets to the length wanted
  let rows = [], H = 0, steps = 0;     // which stored row to show at each place on the rug
  const lay = want => {
    const [start] = panels[order[0]], [end] = panels.end;
    const n = Math.max(2, Math.round((want - start - (ROWS - end)) / step));
    if (n === steps) return;
    steps = n;
    const length = name => (panels[name][1] - panels[name][0]) / step;
    const list = [];
    let left = n;
    for (let i = 0; left >= length(order[i % order.length]); i++) { list.push(order[i % order.length]); left -= length(list.at(-1)); }
    // fill what is left without repeating a neighbour
    if (left === 1 && list.at(-1) === 'band') { list.pop(); left = 2; }
    if (left === 1) list.push('band');
    if (left === 2) list.push(list.at(-1) === 'red' || list.at(-1) === 'indigo' ? 'emerald' : 'red');
    rows = [];
    const add = (from, to) => { for (let y = from; y < to; y++) rows.push(y); };
    add(0, start);
    for (const name of list) add(...panels[name]);
    add(end, ROWS);
    H = rows.length;
  };

  let knot, view, image, out;          // knot size in px, and how many rows show at once
  const size = () => {
    knot = (beside.matches ? rug.clientWidth : rug.clientHeight) / W;
    view = Math.ceil((beside.matches ? rug.clientHeight : rug.clientWidth) / knot) + 1;
    [canvas.width, canvas.height] = beside.matches ? [W, view] : [view, W];
    canvas.style.width = canvas.width * knot + 'px';
    canvas.style.height = canvas.height * knot + 'px';
    image = ctx.createImageData(canvas.width, canvas.height);
    out = new Uint32Array(image.data.buffer);
  };

  let woven = still.matches ? 1 : 0;   // 0 to 1, the entrance
  let at = 0, done = 0;                // rows travelled, and how whole the loose end is

  const place = () => {
    const page = document.documentElement.scrollHeight;
    lay(Math.max(view, page / knot));
    // on small screens the rug is part of the page, so it needs no moving
    const p = beside.matches ? Math.min(1, Math.max(0, scrollY / Math.max(1, page - innerHeight))) : 0;
    at = p * Math.max(0, H - rug.clientHeight / knot);
    done = still.matches ? 1 : Math.max(0, (p - .75) / .25);
  };

  const draw = () => {
    const top = Math.max(0, Math.min(H - view, Math.floor(at))), shift = (woven - 1) * 1.35 + done * .75;
    // threads settle into place as they rise from the loose end
    const settle = v => Math.min(1, Math.max(0, (v / view - .42) / .25)) * (1 - done);
    for (let v = 0; v < view; v++) {
      const y = top + v, f = v / view, loose = settle(v), worn = y % ROWS * W;
      for (let x = 0; x < W; x++) {
        const over = f - cut[x] - shift;
        let c = 0;
        if (!(over > 0 && (x % 2 || wear[worn + x] < over))) {
          const from = y - Math.round(slip[x] * loose);
          if (from >= 0 && from < H) c = paint[source[rows[from] * W + x]];
        }
        out[beside.matches ? v * W + x : (W - 1 - x) * view + v] = c;
      }
    }
    ctx.putImageData(image, 0, 0);
    // the part of a knot that whole rows can't show
    canvas.style.transform = beside.matches ? `translateY(${(top - at) * knot}px)` : '';
  };

  // one loop, running only while something is changing
  let frame = 0, start = 0;
  const tick = now => {
    frame = 0;
    if (woven < 1) {
      start ||= now;
      const t = Math.min(1, (now - start) / 1500);
      woven = t === 1 ? 1 : 1 - (1 - t) ** 3;
    }
    place(); draw();
    if (woven < 1) wake();
  };
  const wake = () => { frame ||= requestAnimationFrame(tick); };

  const fit = () => { size(); place(); draw(); };
  beside.addEventListener('change', fit);
  still.addEventListener('change', () => { woven = 1; wake(); });
  addEventListener('scroll', wake, { passive: true });
  new ResizeObserver(fit).observe(rug);
  new ResizeObserver(wake).observe(document.body);
  fit(); wake();
})();

// Mark the section being read
(() => {
  const links = [...document.querySelectorAll('.bar nav a')];
  const sections = links.map(a => document.querySelector(a.hash));
  const mark = () => {
    const end = scrollY + innerHeight >= document.documentElement.scrollHeight - 2;
    let now = 0;
    sections.forEach((s, i) => { if (s.getBoundingClientRect().top < innerHeight * .4) now = i; });
    if (end) now = sections.length - 1;
    links.forEach((a, i) => i === now ? a.setAttribute('aria-current', 'location') : a.removeAttribute('aria-current'));
  };
  addEventListener('scroll', mark, { passive: true });
  addEventListener('resize', mark);
  mark();
})();

// Section icons weave in once
(() => {
  // watch the heading: a fully clipped icon never counts as visible
  document.querySelectorAll('.weave').forEach(icon => {
    const heading = new IntersectionObserver(([e]) => {
      if (e.isIntersecting) { icon.classList.add('in'); heading.disconnect(); }
    });
    heading.observe(icon.parentElement);
  });
})();

// Contact form
(() => {
  const form = document.querySelector('form'), status = form.querySelector('.status'), button = form.querySelector('button');
  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (!form.elements.access_key.value) { status.textContent = "This form can't send yet. Please reach me on LinkedIn for now."; return; }
    button.disabled = true;
    status.textContent = 'Sending…';
    try {
      const reply = await fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } });
      if (!reply.ok || !(await reply.json()).success) throw new Error(reply.status);
      form.reset();
      status.textContent = 'Your message was sent.';
    } catch {
      status.textContent = "I couldn't confirm that your message was sent. Your text is still here, so you can try again or reach me on LinkedIn.";
    }
    button.disabled = false;
  });
})();

document.getElementById('year').textContent = new Date().getFullYear();
