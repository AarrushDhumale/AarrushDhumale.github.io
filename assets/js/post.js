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
