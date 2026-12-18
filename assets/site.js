// Builds the home page cards and each category page from media.js + data.js
(function () {
  const root = document.body.dataset.root || "";          // "" on home, "../" inside /work
  const cats = SITE.categories;
  const canHover = matchMedia("(hover: hover)").matches;

  /* ---------- video helpers ---------- */
  const enc = p => p.split("/").map(encodeURIComponent).join("/");
  const posterOf = m => `${root}assets/media/${m.id}.jpg`;
  // compressed file when ready, otherwise the original via the _raw link (local preview only)
  const fullOf = m => m.ready ? `${root}assets/media/${m.id}.mp4` : `${root}_raw/${enc(m.raw)}`;
  const loopOf = m => m.loop ? `${root}assets/media/${m.id}-preview.mp4` : `${fullOf(m)}#t=${(m.dur * 0.3).toFixed(1)}`;
  const tall = m => m.h > m.w;
  const fmtDur = s => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, "0")}`;
  const shape = m => m.h / m.w > 1.5 ? "Vertical" : m.h > m.w ? "Portrait" : m.w / m.h > 2 ? "Ultra-wide" : "Landscape";

  const items = MEDIA.map((m, i) => ({ ...m, ...(TEXT[m.file] || {}), order: i }))
    .map(m => ({ ...m, t: m.t || m.file.replace(/\.[^.]+$/, "") }));
  const inCat = slug => items.filter(m => m.cats.includes(slug))
    .sort((a, b) => rank(a) - rank(b) || a.order - b.order);
  // Featured first: top: 1, 2, 3… sets the exact order; top: true comes after those
  function rank(m) { return !m.top ? 1e6 : m.top === true ? 1e3 : m.top; }

  // hover preview: play a muted loop on top of the poster
  function hoverPreview(el, m) {
    if (!canHover) return;
    let v;
    el.addEventListener("mouseenter", () => {
      v = document.createElement("video");
      Object.assign(v, { muted: true, loop: true, playsInline: true, src: loopOf(m) });
      v.className = "hover-vid";
      v.addEventListener("playing", () => v.classList.add("on"), { once: true });
      el.querySelector(".media").appendChild(v);
      v.play().catch(() => {});
    });
    el.addEventListener("mouseleave", () => { if (v) { v.pause(); v.remove(); v = null; } });
  }

  /* ---------- Home ---------- */
  const catBox = document.getElementById("cats");
  if (catBox) {
    const used = new Set(), covers = {};
    cats.forEach(c => { const l = inCat(c.slug); const pick = l.find(m => !used.has(m.id)) || l[0];
      if (pick) { used.add(pick.id); covers[c.slug] = pick; } });
    catBox.innerHTML = cats.map((c, i) => {
      const list = inCat(c.slug), cover = covers[c.slug];
      return `<a class="cat reveal" href="work/${c.slug}.html" data-slug="${c.slug}">
        <div class="media">${c.cover ? `<img src="${root}${c.cover}" alt="">` : cover ? `<img src="${posterOf(cover)}" alt="">` : ""}</div>
        <span class="count">${list.length} videos</span>
        <div class="cat-body">
          <div class="cat-num">0${i + 1}</div>
          <h3>${c.name}</h3>
          <p>${c.short}</p>
          <span class="cat-go">View work <i>→</i></span>
        </div>
      </a>`;
    }).join("");
    catBox.querySelectorAll(".cat").forEach(el => {
      // hover preview only for wide videos: vertical ones get cropped badly in the wide card
      const cover = covers[el.dataset.slug];
      if (cover && cover.w > cover.h) hoverPreview(el, cover);
    });

    const reel = items.find(m => m.cats.includes("showreel"));
    const reelBox = document.getElementById("reel");
    reelBox.querySelector("img").src = reel ? posterOf(reel) : SITE.showreelFallback;
    const playReel = () => reel ? openLB(reel) : openLB(null, "Add your showreel to the 00 Showreel folder");
    reelBox.addEventListener("click", playReel);
    // muted preview of the showreel on hover, so it reads as a video
    if (reel && canHover) {
      let v;
      reelBox.addEventListener("mouseenter", () => {
        v = document.createElement("video");
        Object.assign(v, { muted: true, loop: true, playsInline: true, src: `${root}assets/media/${reel.id}-hover.mp4` });
        v.className = "reel-vid";
        v.addEventListener("playing", () => v && v.classList.add("on"), { once: true });
        reelBox.insertBefore(v, reelBox.querySelector(".play"));
        v.play().catch(() => {});
      });
      reelBox.addEventListener("mouseleave", () => { if (v) { v.pause(); v.remove(); v = null; } });
    }
    document.getElementById("watch-reel").addEventListener("click", playReel);
  }

  /* ---------- Category page ---------- */
  const slug = document.body.dataset.cat;
  if (slug) {
    const c = cats.find(x => x.slug === slug);
    const list = inCat(slug);
    document.title = `${c.name} | Yousef | Video Creator`;
    document.getElementById("cat-title").textContent = c.name;
    document.getElementById("cat-sub").textContent = `${c.short} · ${list.length} videos`;
    document.getElementById("tabs").innerHTML = cats.map(x =>
      `<a href="${x.slug}.html" class="${x.slug === slug ? "on" : ""}">${x.name}</a>`).join("");

    const grid = document.getElementById("grid");
    grid.className = c.tall ? "grid tall" : "masonry";
    grid.innerHTML = list.map((m, i) => `
      <div class="item reveal" data-i="${i}">
        <div class="media" style="aspect-ratio:${c.tall ? "9/16" : m.thumb || `${m.w}/${m.h}`}">
          <img src="${posterOf(m)}" alt="${m.t}" loading="lazy">
          <div class="play"></div>
          <span class="dur">${fmtDur(m.dur)}</span>
          ${m.top ? `<span class="badge">Featured</span>` : ""}
        </div>
        <h4>${m.t}</h4>
        <p>${m.s || `${shape(m)} · ${Math.round(m.fps)} fps`}</p>
      </div>`).join("");
    grid.querySelectorAll(".item").forEach(el => {
      const m = list[el.dataset.i];
      hoverPreview(el, m);
      el.addEventListener("click", () => openLB(m));
    });
  }

  /* ---------- Lightbox video player ---------- */
  const lb = document.getElementById("lb");
  const box = lb.querySelector(".lb-media");
  function openLB(m, msg) {
    lb.querySelector(".lb-box").classList.toggle("tall", !!(m && tall(m)));
    if (m) {
      box.innerHTML = `<video controls autoplay playsinline poster="${posterOf(m)}" src="${fullOf(m)}"></video>`;
      box.style.aspectRatio = `${m.w}/${m.h}`;
    } else {
      box.innerHTML = `<div class="msg"><b>Showreel coming soon</b><span>${msg}</span></div>`;
      box.style.aspectRatio = "16/9";
    }
    lb.querySelector(".lb-meta h4").textContent = m ? m.t : "Showreel 2026";
    lb.querySelector(".lb-meta p").textContent = m ? (m.s || fmtDur(m.dur)) : "";
    lb.classList.add("open");
  }
  function closeLB() { lb.classList.remove("open"); box.innerHTML = ""; }
  lb.addEventListener("click", e => { if (e.target === lb || e.target.closest(".lb-close")) closeLB(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape") closeLB(); });

  /* ---------- Scroll reveal ---------- */
  const io = new IntersectionObserver(es => es.forEach((en, k) => {
    if (en.isIntersecting) { en.target.style.transitionDelay = `${(k % 4) * 60}ms`; en.target.classList.add("in"); io.unobserve(en.target); }
  }), { threshold: 0.08 });
  document.querySelectorAll(".reveal").forEach(el => io.observe(el));
})();
