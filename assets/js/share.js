// "Share this passage": select text in a post -> Share -> an image of the section it sits in,
// plus a ready-made X / LinkedIn draft linking back to that section.
// Runs entirely in the reader's browser, so it works on static GitHub Pages hosting.
//   phones  -> native share sheet with image + quote + link (when the browser supports files)
//   desktop -> copy the image to the clipboard, then open the X / LinkedIn draft and paste it in
(() => {
  const article = document.querySelector("article.post-body");
  if (!article) return;

  const LIB = "https://cdn.jsdelivr.net/npm/html-to-image@1.11.11/dist/html-to-image.js";
  const bgColor = getComputedStyle(document.documentElement).getPropertyValue("--bg").trim() || "#101218";
  const title = (document.querySelector(".post-header h1") || {}).textContent || document.title;

  const h = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  };

  // ---------- floating "Share" button on selection ----------
  const bar = h("button", "share-bar", "Share");
  bar.type = "button";
  bar.setAttribute("aria-label", "Share the selected passage");
  document.body.appendChild(bar);

  let picked = null; // { text, section }

  const readSelection = () => {
    const sel = getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) return null;
    const text = sel.toString().trim().replace(/\s+/g, " ");
    if (text.length < 3) return null;
    const range = sel.getRangeAt(0);
    const node = range.commonAncestorContainer;
    const el = node.nodeType === 1 ? node : node.parentElement;
    if (!article.contains(el)) return null;
    const section = el.closest("section.slide") || article;
    return { text, section, rect: range.getBoundingClientRect() };
  };

  const placeBar = () => {
    const s = readSelection();
    if (!s) { bar.classList.remove("on"); picked = null; return; }
    picked = s;
    const top = window.scrollY + s.rect.top - 44;
    const left = Math.max(8, Math.min(window.scrollX + s.rect.left + s.rect.width / 2 - 34, document.documentElement.clientWidth - 90));
    bar.style.top = Math.max(window.scrollY + 8, top) + "px";
    bar.style.left = left + "px";
    bar.classList.add("on");
  };

  document.addEventListener("selectionchange", () => {
    clearTimeout(placeBar.t);
    placeBar.t = setTimeout(placeBar, 180);
  });
  bar.addEventListener("mousedown", (e) => e.preventDefault()); // keep the selection alive
  bar.addEventListener("click", () => { if (picked) openDialog(picked); });

  // ---------- render a section to PNG ----------
  let libPromise = null;
  const loadLib = () =>
    libPromise ||
    (libPromise = new Promise((resolve, reject) => {
      if (window.htmlToImage) return resolve(window.htmlToImage);
      const s = document.createElement("script");
      s.src = LIB;
      s.onload = () => resolve(window.htmlToImage);
      s.onerror = () => reject(new Error("Could not load the image renderer"));
      document.head.appendChild(s);
    }));

  const renderSection = async (section) => {
    const lib = await loadLib();
    const blob = await lib.toBlob(section, {
      backgroundColor: bgColor,
      pixelRatio: 2,
      style: { padding: "32px", margin: "0", maxWidth: "720px" },
      width: Math.min(section.scrollWidth, 720) + 64,
      filter: (n) => !(n.classList && n.classList.contains("share-bar")),
    });
    return blob;
  };

  // ---------- dialog ----------
  const openDialog = async ({ text, section }) => {
    bar.classList.remove("on");
    const quote = text.length > 240 ? text.slice(0, 237) + "…" : text;
    const link = location.origin + location.pathname + (section.id ? "#" + section.id : "");
    const postText = "“" + quote + "”\n\n" + title.trim();

    const backdrop = h("div", "share-backdrop");
    const dialog = h("div", "share-dialog");
    dialog.setAttribute("role", "dialog");
    dialog.setAttribute("aria-modal", "true");
    dialog.setAttribute("aria-label", "Share this passage");
    dialog.append(h("h2", null, "Share this passage"), h("p", "share-quote", "“" + quote + "”"));
    const preview = h("div", "share-preview", "Rendering the image…");
    const actions = h("div", "share-actions");
    const hint = h("p", "share-hint", "");
    dialog.append(preview, actions, hint);
    backdrop.appendChild(dialog);
    document.body.appendChild(backdrop);

    const close = () => { backdrop.remove(); document.removeEventListener("keydown", onKey); };
    const onKey = (e) => { if (e.key === "Escape") close(); };
    document.addEventListener("keydown", onKey);
    backdrop.addEventListener("click", (e) => { if (e.target === backdrop) close(); });

    const btn = (label, cls, fn) => {
      const b = h("button", "btn" + (cls ? " " + cls : ""), label);
      b.type = "button";
      b.addEventListener("click", fn);
      actions.appendChild(b);
      return b;
    };

    let blob = null;
    let file = null;

    const shareNative = btn("Share…", "", async () => {
      try {
        const data = { title: title.trim(), text: postText, url: link };
        if (file && navigator.canShare && navigator.canShare({ files: [file] })) data.files = [file];
        await navigator.share(data);
      } catch (_) { /* user cancelled */ }
    });
    shareNative.hidden = !navigator.share;

    const copyImg = btn("Copy image", "", async () => {
      try {
        await navigator.clipboard.write([new ClipboardItem({ "image/png": blob })]);
        hint.textContent = "Image copied. Open a draft below and paste it in.";
      } catch (_) {
        hint.textContent = "Your browser blocked the clipboard. Use Download image instead.";
      }
    });
    copyImg.disabled = true;

    const download = btn("Download image", "ghost", () => {
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = (document.location.pathname.split("/").filter(Boolean).pop() || "passage") + ".png";
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    });
    download.disabled = true;

    btn("Draft on X", "ghost", () => {
      const u = "https://twitter.com/intent/tweet?text=" + encodeURIComponent(postText) + "&url=" + encodeURIComponent(link);
      window.open(u, "_blank", "noopener");
    });
    btn("Share on LinkedIn", "ghost", () => {
      window.open("https://www.linkedin.com/sharing/share-offsite/?url=" + encodeURIComponent(link), "_blank", "noopener");
    });
    btn("Copy link", "ghost", async () => {
      try { await navigator.clipboard.writeText(link); hint.textContent = "Link copied."; }
      catch (_) { hint.textContent = link; }
    });
    btn("Close", "ghost", close);

    try {
      blob = await renderSection(section);
      file = new File([blob], "passage.png", { type: "image/png" });
      const img = new Image();
      img.alt = "Image of the section containing this passage";
      img.src = URL.createObjectURL(blob);
      preview.textContent = "";
      preview.appendChild(img);
      copyImg.disabled = !window.ClipboardItem;
      download.disabled = false;
    } catch (err) {
      preview.textContent = "Couldn't render an image of this section. You can still share the quote and link.";
    }
    (actions.querySelector("button:not([hidden]):not([disabled])") || dialog).focus();
  };
})();
