// Home page animation: a lead agent hands tasks to sub-agents and their tools, and
// results travel back. Points near the pointer lean towards it.
(function () {
  var hero = document.querySelector('.hero'), canvas = hero && hero.querySelector('canvas');
  if (!canvas || !canvas.getContext) return;
  var g = canvas.getContext('2d'), N = [], E = [];
  var still = matchMedia('(prefers-reduced-motion: reduce)');
  var wide = matchMedia('(min-width: 976px)');
  var GREY = '138,143,152', BLUE = '124,130,190';

  function add(x, y, r, lead) {
    return N.push({ x: x, y: y, r: r, lead: lead, p: Math.random() * 7, q: Math.random() * 7, dx: 0, dy: 0, glow: 0 }) - 1;
  }
  var hub = add(.5, .5, 9, true), team = [];
  for (var i = 0; i < 6; i++) {
    var a = i / 6 * 2 * Math.PI - 1.3;
    var j = add(.5 + Math.cos(a) * .24, .5 + Math.sin(a) * .27, 5, true);
    team.push(j);
    E.push([hub, j]);
    for (var k = -1; k <= 1; k++) {
      var tool = add(.5 + Math.cos(a + k * .3) * (k ? .43 : .47), .5 + Math.sin(a + k * .3) * (k ? .46 : .49), 2, false);
      E.push([j, tool]);
    }
  }
  team.forEach(function (j, i) { E.push([j, team[(i + 1) % team.length]]); });

  var W, H, box, pointer = null, signals = [], last = 0, frame = 0, visible = true;

  function size() {
    var r = canvas.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
    W = r.width; H = r.height;
    canvas.width = W * dpr; canvas.height = H * dpr;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    // beside the name on wide screens, above it otherwise
    box = wide.matches ? [W * .4, 24, W * .6 - 8, H - 56] : [8, 16, W - 16, H * .52];
    draw(performance.now());
  }

  function line(from, to, colour, alpha) {
    g.strokeStyle = 'rgba(' + colour + ',' + alpha + ')';
    g.beginPath(); g.moveTo(from[0], from[1]); g.lineTo(to[0], to[1]); g.stroke();
  }

  function dot(x, y, r, fill) {
    g.fillStyle = fill;
    g.beginPath(); g.arc(x, y, r, 0, 2 * Math.PI); g.fill();
  }

  function draw(ms) {
    var moving = !still.matches, t = moving ? ms / 1000 : 0;
    g.clearRect(0, 0, W, H);
    g.lineWidth = 1;
    var P = N.map(function (n) {
      var x = box[0] + n.x * box[2] + Math.sin(t * .45 + n.p) * 3.5;
      var y = box[1] + n.y * box[3] + Math.cos(t * .38 + n.q) * 3.5;
      var tx = 0, ty = 0, near = 0;
      if (pointer && moving) {
        var mx = pointer[0] - x, my = pointer[1] - y, m = Math.hypot(mx, my);
        if (m < 150) { near = 1 - m / 150; tx = mx * near * .14; ty = my * near * .14; }
      }
      n.dx += (tx - n.dx) * .07; n.dy += (ty - n.dy) * .07; n.glow += (near - n.glow) * .1;
      return [x + n.dx, y + n.dy];
    });

    E.forEach(function (e) {
      var glow = Math.max(N[e[0]].glow, N[e[1]].glow);
      line(P[e[0]], P[e[1]], glow > .05 || (N[e[0]].lead && N[e[1]].lead) ? BLUE : GREY, .17 + glow * .4);
    });

    // tasks go out along the links, more often near the pointer
    if (moving && ms - last > (pointer ? 220 : 520)) {
      last = ms;
      var close = E.filter(function (e) { return Math.max(N[e[0]].glow, N[e[1]].glow) > .35; });
      var pool = close.length ? close : E;
      signals.push({ e: pool[Math.random() * pool.length | 0], s: ms });
    }
    signals = signals.filter(function (s) { return moving && ms - s.s < 2000; });
    signals.forEach(function (s) {
      var u = Math.max(0, ms - s.s) / 1000, back = u > 1, k = back ? 2 - u : u, a = P[s.e[0]], b = P[s.e[1]];
      var alpha = Math.abs(Math.sin((u % 1) * Math.PI)) * .85;
      dot(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, back ? 1.7 : 2.3,
          'rgba(' + (back ? '205,208,220' : '150,156,215') + ',' + alpha + ')');
    });

    N.forEach(function (n, i) {
      var hollow = n.r > 3.4;
      var colour = 'rgba(' + (n.lead || n.glow > .1 ? BLUE : GREY) + ',' + (.6 + n.glow * .4) + ')';
      dot(P[i][0], P[i][1], n.r + n.glow * 1.5, hollow ? '#0f1012' : colour);
      if (hollow) { g.strokeStyle = colour; g.lineWidth = 1.3; g.stroke(); g.lineWidth = 1; }
    });
  }

  function tick(ms) {
    draw(ms);
    frame = requestAnimationFrame(tick);
  }

  function run() {
    cancelAnimationFrame(frame);
    if (visible && !still.matches) frame = requestAnimationFrame(tick);
    else draw(performance.now());
  }

  hero.classList.add('live');
  hero.addEventListener('pointermove', function (e) {
    var r = canvas.getBoundingClientRect();
    pointer = [e.clientX - r.left, e.clientY - r.top];
  });
  ['pointerleave', 'pointercancel'].forEach(function (type) {
    hero.addEventListener(type, function () { pointer = null; });
  });
  size();
  if (window.ResizeObserver) new ResizeObserver(size).observe(canvas);
  if (window.IntersectionObserver) {
    new IntersectionObserver(function (entries) { visible = entries[0].isIntersecting; run(); }).observe(canvas);
  }
  if (still.addEventListener) still.addEventListener('change', run);
  run();
})();
