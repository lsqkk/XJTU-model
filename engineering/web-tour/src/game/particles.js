// Lightweight 2D Canvas atmospheric particles (春樱花瓣 / 秋桐落叶 / 烟雨细丝).
// Runs cleanly on a separate overlay canvas with near-zero GPU impact, auto-pauses when disabled.
export function createAtmosphereParticles(canvas) {
  const ctx = canvas.getContext('2d');
  let mode = 'none'; // 'none' | 'sakura' | 'autumn' | 'mist'
  let enabled = true;
  let raf = 0;
  let particles = [];
  let lastT = performance.now();

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    const w = window.innerWidth;
    const h = window.innerHeight;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    return { w, h };
  }

  function spawn(w, h, randomY = false) {
    if (mode === 'mist') {
      return {
        x: Math.random() * w,
        y: randomY ? Math.random() * h : -20,
        vx: -18 - Math.random() * 14,
        vy: 380 + Math.random() * 240,
        len: 12 + Math.random() * 18,
        alpha: 0.12 + Math.random() * 0.16,
      };
    }
    const isSakura = mode === 'sakura';
    return {
      x: Math.random() * (w + 120) - 60,
      y: randomY ? Math.random() * h : -20 - Math.random() * 60,
      vx: (isSakura ? 18 : 24) + Math.random() * 22,
      vy: (isSakura ? 26 : 36) + Math.random() * 26,
      size: isSakura ? 4.5 + Math.random() * 4.5 : 7 + Math.random() * 7,
      rot: Math.random() * Math.PI * 2,
      vrot: (Math.random() - 0.5) * 2.2,
      phase: Math.random() * Math.PI * 2,
      alpha: 0.55 + Math.random() * 0.35,
      hue: isSakura ? 344 + Math.random() * 14 : 26 + Math.random() * 18,
    };
  }

  function rebuild() {
    const { w, h } = resize();
    const count = mode === 'mist' ? 58 : mode === 'sakura' ? 34 : mode === 'autumn' ? 24 : 0;
    particles = Array.from({ length: count }, () => spawn(w, h, true));
  }

  function tick(now) {
    if (!enabled || mode === 'none') {
      raf = 0;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      return;
    }
    raf = requestAnimationFrame(tick);
    const dt = Math.min(0.05, (now - lastT) / 1000);
    lastT = now;
    const { w, h } = resize();
    ctx.clearRect(0, 0, w, h);

    if (mode === 'mist') {
      ctx.strokeStyle = 'rgba(215, 228, 242, 0.28)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      for (const p of particles) {
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        if (p.y > h + 20 || p.x < -30) Object.assign(p, spawn(w, h, false));
        ctx.moveTo(p.x, p.y);
        ctx.lineTo(p.x + p.vx * 0.03, p.y + p.len);
      }
      ctx.stroke();
      return;
    }

    for (const p of particles) {
      p.phase += dt * 1.9;
      p.x += (p.vx + Math.sin(p.phase) * 18) * dt;
      p.y += p.vy * dt;
      p.rot += p.vrot * dt;
      if (p.y > h + 30 || p.x > w + 60) Object.assign(p, spawn(w, h, false));

      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rot);
      ctx.globalAlpha = p.alpha;
      if (mode === 'sakura') {
        ctx.fillStyle = `hsl(${p.hue}, 82%, 86%)`;
        ctx.beginPath();
        ctx.ellipse(0, 0, p.size, p.size * 0.56, 0, 0, Math.PI * 2);
        ctx.fill();
      } else {
        ctx.fillStyle = `hsl(${p.hue}, 68%, 48%)`;
        ctx.beginPath();
        ctx.moveTo(0, -p.size);
        ctx.quadraticCurveTo(p.size * 0.8, 0, 0, p.size);
        ctx.quadraticCurveTo(-p.size * 0.8, 0, 0, -p.size);
        ctx.fill();
      }
      ctx.restore();
    }
  }

  return {
    setMode(atmosphereId) {
      const next = atmosphereId === 'sakura' ? 'sakura'
        : atmosphereId === 'autumn' ? 'autumn'
        : atmosphereId === 'mist' ? 'mist' : 'none';
      if (next === mode) return;
      mode = next;
      rebuild();
      if (enabled && mode !== 'none' && !raf) {
        lastT = performance.now();
        raf = requestAnimationFrame(tick);
      } else if (mode === 'none') {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
      }
    },
    setEnabled(flag) {
      enabled = Boolean(flag);
      if (enabled && mode !== 'none' && !raf) {
        lastT = performance.now();
        raf = requestAnimationFrame(tick);
      } else if (!enabled) {
        if (raf) cancelAnimationFrame(raf);
        raf = 0;
        ctx.clearRect(0, 0, canvas.width, canvas.height);
      }
    },
  };
}
