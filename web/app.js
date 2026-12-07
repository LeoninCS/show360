(() => {
  'use strict';

  const OUTFITS = Array.isArray(window.HINA_OUTFITS) ? window.HINA_OUTFITS : [];
  const COMPACT_QUERY = '(max-width: 760px)';
  const MAX_CACHED = 6;
  const AUTO_SPEED = 120; // 度/秒，约 3 秒一圈

  const $ = (sel, root) => (root || document).querySelector(sel);
  const isCompact = () => window.matchMedia(COMPACT_QUERY).matches;

  const el = {
    brandSub: $('#brandSub'),
    chips: $('#chips'),
    list: $('#list'),
    strip: $('#strip'),
    details: $('#details'),
    stage: $('#stage'),
    viewerA: $('#viewerA'),
    viewerB: $('#viewerB'),
    compareSelect: $('#compareSelect'),
    btnAuto: $('#btnAuto'),
    btnCompare: $('#btnCompare'),
    loadText: $('#loadText'),
    loadFill: $('#loadFill'),
  };

  const state = { filter: 'all', currentId: null, compare: false, compareId: null, auto: false };
  let statusLine = null;

  /* ================= 序列帧缓存 ================= */

  const store = new Map();

  function frameCount(outfit) {
    const cfg = outfit.frames || {};
    if (Array.isArray(cfg.files) && cfg.files.length) return cfg.files.length;
    return Math.max(1, Number(cfg.count) || 1);
  }

  function frameUrl(outfit, index) {
    const cfg = outfit.frames || {};
    if (Array.isArray(cfg.files) && cfg.files.length) return cfg.files[index];
    const dir = isCompact() && cfg.dirSmall ? cfg.dirSmall : cfg.dir;
    const pattern = cfg.pattern || '{index:02}';
    const name = pattern.replace(/\{index(?::0?(\d+))?\}/, (_, width) =>
      String(index).padStart(width ? Number(width) : 0, '0'),
    );
    return `${dir}/${name}.${cfg.ext || 'webp'}`;
  }

  function loadImage(src, retries) {
    const left = retries === undefined ? 1 : retries;
    return new Promise((resolve) => {
      const img = new Image();
      img.decoding = 'async';
      img.onload = () => resolve(img);
      img.onerror = () => {
        // 偶发失败时重试一次，避免整套因为一帧没加载出来而缺帧
        if (left > 0) setTimeout(() => loadImage(src, left - 1).then(resolve), 300);
        else resolve(null);
      };
      img.src = src;
    });
  }

  function getEntry(outfit) {
    let entry = store.get(outfit.id);
    if (!entry) {
      const total = frameCount(outfit);
      entry = {
        outfit,
        frames: new Array(total).fill(null),
        total,
        loaded: 0,
        missing: 0,
        single: false,
        full: false,
        token: 0,
        firstStarted: false,
        firstPromise: null,
        restStarted: false,
        restPromise: null,
        listeners: new Set(),
        detachers: {},
        touched: 0,
      };
      store.set(outfit.id, entry);
    }
    entry.touched = performance.now();
    return entry;
  }

  function emit(entry) {
    entry.listeners.forEach((fn) => fn(entry));
  }

  // 先出第 0 帧；找不到序列帧时回退到正面单图
  function loadFirst(entry) {
    if (entry.firstStarted) return entry.firstPromise;
    entry.firstStarted = true;
    entry.firstPromise = (async () => {
      const img = await loadImage(frameUrl(entry.outfit, 0));
      if (img) {
        entry.frames[0] = img;
        entry.loaded = 1;
      } else {
        const cover = await loadImage(entry.outfit.cover);
        entry.single = true;
        entry.full = true;
        entry.total = 1;
        entry.frames = cover ? [cover] : [];
        entry.loaded = cover ? 1 : 0;
      }
      emit(entry);
    })();
    return entry.firstPromise;
  }

  // 其余帧 4 路并发；token 变化时中止（切换造型时停掉旧的一套）
  function loadRest(entry) {
    if (entry.full || entry.single || entry.restStarted) return entry.restPromise;
    entry.restStarted = true;
    const token = (entry.token += 1);
    entry.restPromise = (async () => {
      let next = 1;
      const worker = async () => {
        while (next < entry.total) {
          if (entry.token !== token) return;
          const index = next++;
          const img = await loadImage(frameUrl(entry.outfit, index));
          if (entry.token !== token) return;
          if (img) {
            entry.frames[index] = img;
            entry.loaded += 1;
          } else {
            entry.missing += 1;
          }
          emit(entry);
        }
      };
      await Promise.all([worker(), worker(), worker(), worker()]);
      if (entry.token !== token) return;
      entry.full = true;
      emit(entry);
    })();
    return entry.restPromise;
  }

  function cancelRest(entry) {
    if (!entry || entry.full) return;
    entry.token += 1;
    entry.restStarted = false;
    entry.restPromise = null;
  }

  function evict(keep) {
    if (store.size <= MAX_CACHED) return;
    const stale = [...store.values()]
      .filter((entry) => !keep.has(entry.outfit.id))
      .sort((a, b) => a.touched - b.touched);
    while (store.size > MAX_CACHED && stale.length) {
      const entry = stale.shift();
      cancelRest(entry);
      Object.values(entry.detachers).forEach((fn) => fn && fn());
      store.delete(entry.outfit.id);
    }
  }

  /* ================= 转盘查看器 ================= */

  class Turntable {
    constructor(root, handlers) {
      this.root = root;
      this.canvas = $('canvas', root);
      this.ctx = this.canvas.getContext('2d');
      this.badge = $('.badge', root);
      this.onAngle = (handlers && handlers.onAngle) || (() => {});
      this.onDragStart = (handlers && handlers.onDragStart) || (() => {});
      this.entry = null;
      this.angle = 0;
      this.drawnAngle = NaN;
      this.velocity = 0;
      this.auto = false;
      this.dragging = false;
      this.reset = null;
      this.raf = 0;
      this.last = 0;
      this.cssW = 1;
      this.moved = 0;
      this.lastTap = 0;
      this.tick = this.tick.bind(this);
      this.bind();
    }

    get multi() {
      return !!this.entry && !this.entry.single && this.entry.total > 1;
    }

    setEntry(entry) {
      this.entry = entry;
      this.canvas.classList.toggle('is-static', !this.multi);
      this.draw();
    }

    setAuto(on) {
      this.auto = on && this.multi;
      if (this.auto) {
        this.velocity = 0;
        this.reset = null;
        this.kick();
      }
    }

    index() {
      const total = this.entry ? this.entry.total : 1;
      if (total <= 1) return 0;
      const deg = ((this.angle % 360) + 360) % 360;
      return Math.round((deg / 360) * total) % total;
    }

    currentImage() {
      const entry = this.entry;
      if (!entry) return null;
      const frames = entry.frames;
      const total = frames.length;
      if (total === 0) return null;
      const index = Math.min(this.index(), total - 1);
      if (frames[index]) return frames[index];
      for (let d = 1; d < total; d += 1) {
        const ahead = (index + d) % total;
        const behind = (index - d + total) % total;
        if (frames[ahead]) return frames[ahead];
        if (frames[behind]) return frames[behind];
      }
      return null;
    }

    resize(width, height, dpr) {
      this.cssW = width;
      this.canvas.width = Math.round(width * dpr);
      this.canvas.height = Math.round(height * dpr);
      this.drawnAngle = NaN;
      this.draw();
    }

    draw() {
      const { ctx, canvas } = this;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      this.drawnAngle = this.angle;
      const img = this.currentImage();
      this.updateBadge();
      if (!img) return;
      const iw = img.naturalWidth || img.width;
      const ih = img.naturalHeight || img.height;
      // 源图左、右、上各裁掉 3px，避开视频压缩与 WebP 编码在边缘留下的非纯白像素
      const inset = 3;
      const sw = iw - inset * 2;
      const sh = ih - inset;
      const scale = Math.min(canvas.width / sw, canvas.height / sh);
      const dw = sw * scale;
      const dh = sh * scale;
      // 底部对齐，让脚始终落在地面阴影上
      ctx.drawImage(img, inset, inset, sw, sh, (canvas.width - dw) / 2, canvas.height - dh, dw, dh);
    }

    updateBadge() {
      const entry = this.entry;
      if (!entry) {
        this.badge.textContent = '–';
      } else if (entry.single) {
        this.badge.textContent = '正面单图';
      } else {
        const shown = String(this.index() + 1).padStart(2, '0');
        this.badge.textContent = `${shown} / ${entry.total}`;
      }
    }

    degPerPx() {
      return 360 / Math.max(1, this.cssW * 0.9);
    }

    bind() {
      const canvas = this.canvas;

      canvas.addEventListener('pointerdown', (ev) => {
        if (!this.multi) return;
        if (ev.button) return;
        this.dragging = true;
        this.auto = false;
        this.velocity = 0;
        this.reset = null;
        this.moved = 0;
        this.startX = ev.clientX;
        this.startAngle = this.angle;
        this.lastT = performance.now();
        try {
          canvas.setPointerCapture(ev.pointerId);
        } catch (err) {
          /* 某些环境不支持指针捕获，忽略 */
        }
        canvas.classList.add('is-dragging');
        this.onDragStart(this);
        this.kick();
      });

      canvas.addEventListener('pointermove', (ev) => {
        if (!this.dragging) return;
        const now = performance.now();
        const dt = Math.max(1, now - this.lastT) / 1000;
        const next = this.startAngle + (ev.clientX - this.startX) * this.degPerPx();
        this.velocity = this.velocity * 0.5 + ((next - this.angle) / dt) * 0.5;
        this.angle = next;
        this.moved = Math.abs(ev.clientX - this.startX);
        this.lastT = now;
        this.kick();
      });

      const release = (ev) => {
        if (!this.dragging) return;
        this.dragging = false;
        canvas.classList.remove('is-dragging');
        try {
          canvas.releasePointerCapture(ev.pointerId);
        } catch (err) {
          /* 同上 */
        }
        // 松手前已经停住，就不给惯性
        if (performance.now() - this.lastT > 80) this.velocity = 0;
        const now = performance.now();
        if (now - this.lastTap < 320 && this.moved < 8) this.toFront();
        this.lastTap = now;
        this.kick();
      };

      canvas.addEventListener('pointerup', release);
      canvas.addEventListener('pointercancel', release);
    }

    toFront() {
      if (!this.multi) return;
      this.reset = {
        from: this.angle,
        to: Math.round(this.angle / 360) * 360,
        t0: performance.now(),
        dur: 420,
      };
      this.velocity = 0;
      this.auto = false;
      this.kick();
    }

    kick() {
      if (this.raf) return;
      this.last = performance.now();
      this.raf = requestAnimationFrame(this.tick);
    }

    tick(now) {
      const dt = Math.min(0.05, (now - this.last) / 1000);
      this.last = now;

      if (!this.dragging) {
        if (this.reset) {
          const k = Math.min(1, (now - this.reset.t0) / this.reset.dur);
          const ease = 1 - Math.pow(1 - k, 3);
          this.angle = this.reset.from + (this.reset.to - this.reset.from) * ease;
          if (k >= 1) this.reset = null;
        } else if (this.auto) {
          this.angle += AUTO_SPEED * dt;
        } else if (Math.abs(this.velocity) > 1) {
          this.angle += this.velocity * dt;
          this.velocity *= Math.pow(0.02, dt);
        } else {
          this.velocity = 0;
        }
      }

      if (this.angle !== this.drawnAngle) {
        this.draw();
        this.onAngle(this, this.angle);
      }

      const busy = this.dragging || this.auto || this.reset || this.velocity !== 0;
      if (busy) {
        this.raf = requestAnimationFrame(this.tick);
      } else {
        this.raf = 0;
      }
    }
  }

  const viewA = new Turntable(el.viewerA, { onAngle: syncAngle, onDragStart: stopAuto });
  const viewB = new Turntable(el.viewerB, { onAngle: syncAngle, onDragStart: stopAuto });
  let syncing = false;

  // 两个查看器共用一个角度：谁在动谁驱动另一个
  function syncAngle(source, angle) {
    if (syncing) return;
    syncing = true;
    const other = source === viewA ? viewB : viewA;
    if (other.entry) {
      other.angle = angle;
      other.draw();
    }
    syncing = false;
    el.stage.style.setProperty('--px', (Math.sin((angle * Math.PI) / 180) * 14).toFixed(2));
  }

  /* ================= 数据与渲染 ================= */

  function byId(id) {
    return OUTFITS.find((o) => o.id === id) || null;
  }

  function visible() {
    return state.filter === 'all' ? OUTFITS : OUTFITS.filter((o) => o.category === state.filter);
  }

  function categories() {
    const map = new Map();
    OUTFITS.forEach((o) => map.set(o.category, (map.get(o.category) || 0) + 1));
    return map;
  }

  function statusText(entry) {
    if (entry.single) return '序列帧未生成 · 当前显示正面单图';
    if (!entry.full) return `序列帧加载中 ${entry.loaded} / ${entry.total}`;
    if (entry.missing > 0) return `序列帧 ${entry.loaded} / ${entry.total} 帧可用（缺 ${entry.missing} 帧）`;
    return `序列帧 ${entry.total} 帧已就绪`;
  }

  function renderChips() {
    const frag = document.createDocumentFragment();
    const add = (label, value, count) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'chip';
      btn.dataset.value = value;
      btn.setAttribute('aria-pressed', String(state.filter === value));
      const text = document.createElement('span');
      text.textContent = label;
      const num = document.createElement('b');
      num.textContent = String(count);
      btn.append(text, num);
      btn.addEventListener('click', () => setFilter(value));
      frag.appendChild(btn);
    };
    add('全部', 'all', OUTFITS.length);
    categories().forEach((count, category) => add(category, category, count));
    el.chips.replaceChildren(frag);
  }

  // 列表和缩略图条用小图；没有小图时回退到正面原图
  function thumbImage(outfit) {
    const img = document.createElement('img');
    img.src = outfit.thumb || outfit.cover.replace('assets/cover/', 'assets/thumb/');
    img.alt = '';
    img.loading = 'lazy';
    img.decoding = 'async';
    let fallbackUsed = false;
    img.onerror = () => {
      if (fallbackUsed) return;
      fallbackUsed = true;
      img.src = outfit.cover;
    };
    return img;
  }

  function thumbButton(outfit) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.dataset.id = outfit.id;
    const img = thumbImage(outfit);
    btn.appendChild(img);
    btn.addEventListener('click', () => select(outfit.id));
    return btn;
  }

  function renderList() {
    const frag = document.createDocumentFragment();
    visible().forEach((outfit) => {
      const li = document.createElement('li');
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.dataset.id = outfit.id;
      const img = thumbImage(outfit);
      img.width = 40;
      img.height = 71;
      const txt = document.createElement('span');
      txt.className = 'txt';
      const name = document.createElement('span');
      name.className = 'name';
      name.textContent = outfit.name;
      const meta = document.createElement('span');
      meta.className = 'meta';
      meta.textContent = `${outfit.id} · ${outfit.category}`;
      txt.append(name, meta);
      btn.append(img, txt);
      btn.addEventListener('click', () => select(outfit.id));
      li.appendChild(btn);
      frag.appendChild(li);
    });
    el.list.replaceChildren(frag);
  }

  function renderStrip() {
    const frag = document.createDocumentFragment();
    visible().forEach((outfit) => {
      const btn = thumbButton(outfit);
      btn.setAttribute('aria-label', `${outfit.id} ${outfit.name}`);
      frag.appendChild(btn);
    });
    el.strip.replaceChildren(frag);
  }

  function renderCompareSelect() {
    const frag = document.createDocumentFragment();
    OUTFITS.forEach((outfit) => {
      const opt = document.createElement('option');
      opt.value = outfit.id;
      opt.textContent = `${outfit.id} ${outfit.name}`;
      frag.appendChild(opt);
    });
    el.compareSelect.replaceChildren(frag);
  }

  // 只滚动列表/缩略图条自身，不让整页跟着滚动
  function reveal(container, item, horizontal) {
    if (!container || !item) return;
    const c = container.getBoundingClientRect();
    const r = item.getBoundingClientRect();
    if (horizontal) {
      if (r.left < c.left) container.scrollLeft -= c.left - r.left + 8;
      else if (r.right > c.right) container.scrollLeft += r.right - c.right + 8;
    } else if (r.top < c.top) {
      container.scrollTop -= c.top - r.top + 8;
    } else if (r.bottom > c.bottom) {
      container.scrollTop += r.bottom - c.bottom + 8;
    }
  }

  function updateActive() {
    [el.list, el.strip].forEach((root) => {
      let active = null;
      root.querySelectorAll('button[data-id]').forEach((btn) => {
        const on = btn.dataset.id === state.currentId;
        btn.setAttribute('aria-current', String(on));
        if (on) active = btn;
      });
      if (!active) return;
      if (root === el.strip) reveal(el.strip, active, true);
      else reveal(el.list.parentElement, active, false);
    });
  }

  function renderDetails(outfit) {
    const frag = document.createDocumentFragment();

    const head = document.createElement('div');
    head.className = 'd-head';
    const no = document.createElement('span');
    no.className = 'd-no';
    no.textContent = outfit.id;
    const title = document.createElement('h2');
    title.textContent = outfit.name;
    const cat = document.createElement('span');
    cat.className = 'd-cat';
    cat.textContent = outfit.category;
    head.append(no, title, cat);

    const scene = document.createElement('p');
    scene.className = 'd-scene';
    scene.textContent = outfit.scene || '';

    const heading = document.createElement('h3');
    heading.textContent = '服装要点';
    const points = document.createElement('ul');
    points.className = 'd-points';
    (outfit.points || []).forEach((text) => {
      const li = document.createElement('li');
      li.textContent = text;
      points.appendChild(li);
    });

    statusLine = document.createElement('p');
    statusLine.className = 'd-status';

    frag.append(head, scene, heading, points, statusLine);
    el.details.replaceChildren(frag);
  }

  /* ================= 交互 ================= */

  function attach(entry, key, viewer, onChange) {
    const detach = entry.detachers[key];
    if (detach) detach();
    const listener = () => {
      viewer.draw();
      if (onChange) onChange(entry);
    };
    entry.listeners.add(listener);
    entry.detachers[key] = () => entry.listeners.delete(listener);
  }

  function updateHud(entry) {
    const text = statusText(entry);
    el.loadText.textContent = text;
    el.loadFill.style.width = entry.single ? '0%' : `${(entry.loaded / entry.total) * 100}%`;
    if (statusLine) statusLine.textContent = text;
    el.btnAuto.disabled = !viewA.multi;
  }

  function setAuto(on) {
    state.auto = on && viewA.multi;
    el.btnAuto.setAttribute('aria-pressed', String(state.auto));
    viewA.setAuto(state.auto);
    viewB.setAuto(false); // 对比视图跟随主视图
  }

  function stopAuto() {
    if (state.auto) setAuto(false);
  }

  function defaultCompareId(outfit) {
    if (outfit && outfit.pair && outfit.pair !== outfit.id && byId(outfit.pair)) return outfit.pair;
    const i = OUTFITS.findIndex((o) => o.id === state.currentId);
    const next = OUTFITS[(i + 1) % OUTFITS.length];
    return next ? next.id : null;
  }

  function syncCompare() {
    el.viewerB.hidden = !state.compare;
    el.btnCompare.setAttribute('aria-pressed', String(state.compare));
    if (!state.compare) {
      cancelRest(store.get(state.compareId));
      layout();
      return;
    }
    const outfit = byId(state.compareId);
    if (!outfit) {
      layout();
      return;
    }
    el.compareSelect.value = outfit.id;
    const entry = getEntry(outfit);
    attach(entry, 'B', viewB, null);
    viewB.setEntry(entry);
    viewB.angle = viewA.angle;
    viewB.canvas.setAttribute('aria-label', `${outfit.name} 全身图（对比）`);
    loadFirst(entry).then(() => {
      viewB.draw();
      if (state.compare && state.compareId === outfit.id) loadRest(entry);
    });
    layout();
  }

  function toggleCompare() {
    state.compare = !state.compare;
    if (state.compare) {
      state.compareId = defaultCompareId(byId(state.currentId));
      renderCompareSelect();
    }
    syncCompare();
  }

  function prefetchNeighbours(outfit) {
    const list = visible();
    const i = list.findIndex((o) => o.id === outfit.id);
    const neighbours = [list[i - 1], list[i + 1]].filter(Boolean);
    neighbours.forEach((o) => loadFirst(getEntry(o)));
    const keep = new Set([outfit.id, state.compareId, ...neighbours.map((o) => o.id)]);
    evict(keep);
  }

  function select(id, options) {
    const outfit = byId(id);
    if (!outfit) return;
    state.currentId = outfit.id;

    store.forEach((entry) => {
      if (entry.outfit.id !== outfit.id) cancelRest(entry);
    });

    const entry = getEntry(outfit);
    attach(entry, 'A', viewA, updateHud);
    viewA.setEntry(entry);
    viewA.canvas.setAttribute('aria-label', `${outfit.name} 全身图`);
    updateHud(entry);

    loadFirst(entry).then(() => {
      viewA.draw();
      if (state.currentId !== outfit.id) return;
      loadRest(entry);
      prefetchNeighbours(outfit);
    });

    renderDetails(outfit);
    updateActive();
    syncCompare();
    if (!options || options.updateHash !== false) {
      history.replaceState(null, '', `#${outfit.id}`);
    }
  }

  function setFilter(value) {
    state.filter = value;
    renderChips();
    renderList();
    renderStrip();
    const list = visible();
    if (list.length && !list.some((o) => o.id === state.currentId)) {
      select(list[0].id);
    } else {
      updateActive();
    }
  }

  function step(delta) {
    const list = visible();
    if (!list.length) return;
    const i = list.findIndex((o) => o.id === state.currentId);
    const next = list[(i + delta + list.length) % list.length];
    select(next.id);
  }

  // 查看器固定 9:16，按舞台可用空间取最大尺寸
  function layout() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = el.stage.getBoundingClientRect();
    const compact = isCompact();
    const short = !compact && window.innerHeight <= 500;
    const padX = compact ? 24 : 48;
    const padTop = compact ? 12 : short ? 10 : 24;
    const padBottom = compact ? 12 : short ? 10 : 28;
    const gap = state.compare ? 24 : 0;
    const count = state.compare ? 2 : 1;
    const availW = rect.width - padX - gap;
    const availH = rect.height - padTop - padBottom;
    const width = Math.max(120, Math.min(availW / count, (availH * 9) / 16));
    const height = (width * 16) / 9;
    const views = state.compare ? [viewA, viewB] : [viewA];
    views.forEach((view) => {
      view.root.style.width = `${width}px`;
      view.root.style.height = `${height}px`;
      view.resize(width, height, dpr);
    });
  }

  function init() {
    if (!OUTFITS.length) return;
    el.brandSub.textContent = `${OUTFITS.length} 套造型 · 360° 转盘`;
    renderChips();
    renderList();
    renderStrip();
    renderCompareSelect();

    const fromHash = byId(location.hash.slice(1));
    const first = fromHash || OUTFITS[0];
    select(first.id);

    el.btnAuto.addEventListener('click', () => setAuto(!state.auto));
    el.btnCompare.addEventListener('click', toggleCompare);
    el.compareSelect.addEventListener('change', () => {
      state.compareId = el.compareSelect.value;
      syncCompare();
    });

    document.addEventListener('keydown', (ev) => {
      const tag = ev.target && ev.target.tagName;
      if (tag === 'INPUT' || tag === 'SELECT' || tag === 'TEXTAREA') return;
      if (ev.key === 'ArrowRight') step(1);
      else if (ev.key === 'ArrowLeft') step(-1);
      else if (ev.key === ' ' || ev.code === 'Space') {
        ev.preventDefault();
        setAuto(!state.auto);
      } else if (ev.key === 'c' || ev.key === 'C') toggleCompare();
      else if (ev.key === 'Home') viewA.toFront();
    });

    window.addEventListener('hashchange', () => {
      const id = location.hash.slice(1);
      if (id && id !== state.currentId) select(id, { updateHash: false });
    });

    if ('ResizeObserver' in window) new ResizeObserver(layout).observe(el.stage);
    window.addEventListener('resize', layout);
    layout();
  }

  init();
})();
