// Step-through figures: dims the diagram except the area for the current step.
// Step 0 is the untouched diagram.
(() => {
  for (const fig of document.querySelectorAll(".stepper:not([data-ready])")) {
    fig.dataset.ready = "";
    const svg = fig.querySelector(".stepper-mask");
    const path = svg.querySelector("path");
    const ring = svg.querySelector("rect");
    const bar = fig.querySelector(".stepper-bar");
    const out = fig.querySelector(".stepper-text");
    const back = bar.querySelector('[data-act="back"]');
    const next = bar.querySelector('[data-act="next"]');
    const steps = [...fig.querySelectorAll(".stepper-steps li")];
    const { width, height } = svg.viewBox.baseVal;
    let at = 0;

    const show = (n) => {
      at = (n + steps.length + 1) % (steps.length + 1);
      const li = steps[at - 1];
      svg.toggleAttribute("hidden", !li);
      if (li) {
        const [x, y, w, h] = li.dataset.box.split(",").map(Number);
        path.setAttribute("d", `M0 0H${width}V${height}H0Z M${x} ${y}h${w}v${h}h${-w}Z`);
        Object.entries({ x, y, width: w, height: h }).forEach(([k, v]) => ring.setAttribute(k, v));
      }
      out.textContent = li ? `${at} / ${steps.length}. ${li.textContent}` : `${steps.length} steps in one turn.`;
      back.disabled = at === 0;
      next.textContent = at === 0 ? "Step through" : at === steps.length ? "Start over" : "Next";
    };

    bar.addEventListener("click", (e) => {
      const act = e.target.closest("button")?.dataset.act;
      if (act) show(at + (act === "next" ? 1 : -1));
    });
    bar.hidden = false;
    show(0);
  }
})();
