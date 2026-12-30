// Post page behaviour:
//  1. wraps the post body into <section class="slide"> blocks, split at every <hr> (a `---` line in markdown)
//  2. wraps tables so they scroll sideways on phones
//  3. lightbox: click a figure to view it full screen
//  4. slide mode: "View as slides" or a #slides / #slides-N link opens the post as a deck
(() => {
  const article = document.querySelector("article.post-body");
  if (!article) return;

  // ---------- 1. split into sections ----------
  const sections = [];
  let current = null;
  const newSection = () => {
    current = document.createElement("section");
    current.className = "slide";
    sections.push(current);
  };
  newSection();
  for (const node of [...article.childNodes]) {
    if (node.nodeName === "HR") {
      newSection();
    } else {
      current.appendChild(node);
    }
  }
  article.textContent = "";
  const real = sections.filter((s) => s.textContent.trim() || s.querySelector("img, canvas, svg, table"));
  real.forEach((s, i) => {
    s.id = "s-" + (i + 1);
    if (i > 0) article.appendChild(document.createElement("hr"));
    article.appendChild(s);
  });

  // ---------- 2. table scroll wrappers ----------
  for (const t of article.querySelectorAll("table")) {
    if (t.parentElement.classList.contains("table-wrap")) continue;
    const w = document.createElement("div");
    w.className = "table-wrap";
    t.replaceWith(w);
    w.appendChild(t);
  }

  // ---------- 3. lightbox ----------
  article.addEventListener("click", (e) => {
    const img = e.target.closest(".fig img");
    if (!img) return;
    const box = document.createElement("div");
    box.className = "lightbox";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-label", img.alt || "Figure");
    const big = img.cloneNode();
    big.removeAttribute("style");
    box.appendChild(big);
    const close = () => { box.remove(); document.removeEventListener("keydown", onKey); };
    const onKey = (ev) => { if (ev.key === "Escape") close(); };
    box.addEventListener("click", close);
    document.addEventListener("keydown", onKey);
    document.body.appendChild(box);
  });

  // ---------- contents list, heading links, figure and note numbers ----------
  // numbered here because CSS counters skip the hidden slides in slide mode
  article.querySelectorAll("figcaption").forEach((c, i) => (c.dataset.n = i + 1));
  article.querySelectorAll(".note-ref").forEach((n, i) => {
    n.dataset.n = i + 1;
    if (n.nextElementSibling) n.nextElementSibling.dataset.n = i + 1;
  });

  // lazy images have no reserved height, so load them all once the page is up or section links land short
  const loadImages = () => article.querySelectorAll('img[loading="lazy"]').forEach((i) => (i.loading = "eager"));
  if (document.readyState === "complete") loadImages();
  else window.addEventListener("load", loadImages);

  const headings = [...article.querySelectorAll("h2[id], h3[id]")];
  const rail = document.querySelector(".toc");
  const menu = document.querySelector(".toc-menu");
  const links = new Map(); // heading -> its contents links
  if (rail && menu && headings.filter((h) => h.tagName === "H2").length >= 3) {
    const sections = new Map(); // heading -> the section items (one per list) it belongs to
    for (const box of [rail, menu]) {
      const list = document.createElement("ol");
      let section, sub;
      for (const h of headings) {
        const li = document.createElement("li");
        const a = document.createElement("a");
        a.href = "#" + h.id;
        a.textContent = h.textContent;
        li.appendChild(a);
        if (h.tagName === "H3" && section) {
          if (!sub) section.appendChild((sub = document.createElement("ol")));
          sub.appendChild(li);
        } else {
          list.appendChild((section = li));
          sub = null;
        }
        links.set(h, [...(links.get(h) || []), a]);
        sections.set(h, [...(sections.get(h) || []), section]);
      }
      box.appendChild(list);
      box.hidden = false;
    }
    menu.addEventListener("click", (e) => { if (e.target.closest("a")) menu.open = false; });

    // how far through the post the reader is, and a way back up
    const percent = document.createElement("span");
    rail.querySelector(".toc-title").appendChild(percent);
    const top = document.createElement("a");
    top.className = "toc-top";
    top.href = "#main";
    top.textContent = "↑ Back to top";
    rail.appendChild(top);
    const progress = () => {
      const { top: y, height } = article.getBoundingClientRect();
      const done = Math.min(1, Math.max(0, -y / Math.max(1, height - innerHeight)));
      rail.style.setProperty("--done", done);
      percent.textContent = Math.round(done * 100) + "%";
    };
    addEventListener("scroll", progress, { passive: true });
    addEventListener("resize", progress);
    new ResizeObserver(progress).observe(article);

    // a heading "intersects" while it is above the line 30% down the screen; the last such one is current
    const above = new Set();
    const observer = new IntersectionObserver(
      (entries) => {
        for (const e of entries) above[e.isIntersecting ? "add" : "delete"](e.target);
        const current = headings.filter((h) => above.has(h)).pop();
        for (const [h, as] of links)
          for (const a of as) h === current ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current");
        const open = sections.get(current) || [];
        for (const li of new Set([...sections.values()].flat())) li.classList.toggle("open", open.includes(li));
      },
      { rootMargin: "1000000px 0px -70% 0px" }
    );
    headings.forEach((h) => observer.observe(h));
  }

  for (const h of headings) {
    const a = document.createElement("a");
    a.className = "anchor";
    a.href = "#" + h.id;
    a.textContent = "#";
    a.setAttribute("aria-label", "Link to this section");
    h.appendChild(a);
  }

  // ---------- 4. slide mode ----------
  if (!article.hasAttribute("data-slides")) return;

  const header = document.getElementById("post-header");
  const titleSlide = document.createElement("section");
  titleSlide.className = "slide title-slide";
  titleSlide.id = "s-0";
  if (header) titleSlide.innerHTML = header.innerHTML;
  article.prepend(titleSlide);
  const slides = [titleSlide, ...real];

  let idx = 0;
  let controls, progress, counter;

  const buildControls = () => {
    progress = document.createElement("div");
    progress.className = "slide-progress";
    controls = document.createElement("div");
    controls.className = "slide-controls";
    controls.innerHTML =
      '<button type="button" data-act="prev" aria-label="Previous slide">←</button>' +
      '<span class="slide-counter" aria-live="polite"></span>' +
      '<button type="button" data-act="next" aria-label="Next slide">→</button>' +
      '<button type="button" data-act="exit">Exit</button>';
    counter = controls.querySelector(".slide-counter");
    controls.addEventListener("click", (e) => {
      const act = e.target.closest("button")?.dataset.act;
      if (act === "prev") go(idx - 1);
      if (act === "next") go(idx + 1);
      if (act === "exit") exit();
    });
    document.body.append(progress, controls);
  };

  const go = (n) => {
    idx = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach((s, i) => s.classList.toggle("active", i === idx));
    counter.textContent = idx + 1 + " / " + slides.length;
    progress.style.width = ((idx + 1) / slides.length) * 100 + "%";
    article.scrollTop = 0;
    history.replaceState(null, "", idx === 0 ? "#slides" : "#slides-" + (idx + 1)); // matches the on-screen counter
    window.dispatchEvent(new Event("resize")); // let charts size themselves
  };

  const enter = (n) => {
    if (!controls) buildControls();
    controls.hidden = false;
    progress.hidden = false;
    document.body.classList.add("slides-on");
    go(n);
  };

  const exit = () => {
    document.body.classList.remove("slides-on");
    slides.forEach((s) => s.classList.remove("active"));
    if (controls) { controls.hidden = true; progress.hidden = true; }
    const target = slides[idx];
    history.replaceState(null, "", location.pathname + location.search);
    if (idx > 0 && target) target.scrollIntoView();
    window.dispatchEvent(new Event("resize"));
  };

  const fromHash = () => {
    const m = location.hash.match(/^#slides(?:-(\d+))?$/);
    if (m) enter(m[1] ? parseInt(m[1], 10) - 1 : 0);
  };

  document.querySelectorAll(".slides-cta").forEach((a) =>
    a.addEventListener("click", (e) => { e.preventDefault(); enter(0); })
  );

  document.addEventListener("keydown", (e) => {
    if (!document.body.classList.contains("slides-on")) return;
    if (document.querySelector(".lightbox, .share-backdrop")) return;
    // leave Enter and space to whatever control has focus
    if ((e.key === " " || e.key === "Enter") && e.target.closest("button, a, input, summary")) return;
    if (["ArrowRight", "PageDown", " ", "Enter"].includes(e.key)) { e.preventDefault(); go(idx + 1); }
    else if (["ArrowLeft", "PageUp", "Backspace"].includes(e.key)) { e.preventDefault(); go(idx - 1); }
    else if (e.key === "Home") go(0);
    else if (e.key === "End") go(slides.length - 1);
    else if (e.key === "Escape") exit();
  });

  let touchX = null, touchY = null;
  article.addEventListener("touchstart", (e) => { touchX = e.touches[0].clientX; touchY = e.touches[0].clientY; }, { passive: true });
  article.addEventListener("touchend", (e) => {
    if (touchX === null || !document.body.classList.contains("slides-on")) return;
    const dx = e.changedTouches[0].clientX - touchX;
    const dy = e.changedTouches[0].clientY - touchY;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) go(idx + (dx < 0 ? 1 : -1));
    touchX = null;
  });

  window.addEventListener("hashchange", fromHash);
  fromHash();
})();
