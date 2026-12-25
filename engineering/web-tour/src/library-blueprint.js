import blueprintData from './campus-blueprint.json';

export const BLUEPRINT_DATA = blueprintData;

// Verified OSM-aligned XJTU Xingqing Campus building & landmark labels (Three.js x, z).
export const CAMPUS_LABELS = [
  { id: 'library', name: '钱学森图书馆', x: -1, z: -26, camera: 'entrance', major: true },
  { id: 'four-inv', name: '四大发明广场', x: -2, z: 66, camera: 'entrance', major: false },
  { id: 'tower', name: '腾飞塔', x: 0, z: -206, camera: 'north-axis', major: true },
  { id: 'north-gate', name: '北门', x: 0, z: -455, major: true },
  { id: 'main-e', name: '主楼 E 座', x: -3, z: 239, camera: 'main-hall', major: true },
  { id: 'main-b', name: '主 B', x: -36, z: 187, major: false },
  { id: 'main-a', name: '主 A', x: 28, z: 188, major: false },
  { id: 'main-c', name: '主 C', x: -27, z: 291, major: false },
  { id: 'main-d', name: '主 D', x: 26, z: 291, major: false },
  { id: 'siyuan', name: '思源活动中心', x: -7, z: 442, major: true },
  { id: 'museum', name: '西迁博物馆', x: 72, z: 503, major: false },
  { id: 'south-gate', name: '南门', x: 0, z: 585, camera: 'south-gate', major: true },
  { id: 'yifu-sci', name: '逸夫科学馆', x: 103, z: 65, major: false },
  { id: 'yifu-eng', name: '逸夫工程馆', x: -107, z: 32, major: false },
  { id: 'teach-1', name: '教一楼', x: 119, z: -38, major: false },
  { id: 'teach-2', name: '教二楼', x: -111, z: -50, major: false },
  { id: 'east-1', name: '东一楼', x: 254, z: -382, major: false },
  { id: 'east-2', name: '东二楼', x: 264, z: -293, major: false },
  { id: 'west-2', name: '西二楼', x: -259, z: -289, major: false },
  { id: 'pengkang', name: '彭康楼', x: -114, z: 197, major: false },
  { id: 'kangqiao', name: '康桥苑', x: 183, z: 199, major: false },
  { id: 'wutong', name: '梧桐苑', x: -228, z: 213, major: false },
  { id: 'track', name: '东田径场', x: 225, z: 25, major: true },
  { id: 'soccer', name: '东南足球场', x: 115, z: 403, major: false },
  { id: 'som', name: '管理学院', x: -200, z: 578, major: false },
  { id: 'lake', name: '兴庆湖', x: 18, z: -615, major: true },
];

// Draw real OSM campus geometry on a 2D canvas.
// Used for both the fullscreen architectural blueprint loader and the live minimap.
function drawPoly(ctx, flat, toX, toY, close = true) {
  if (flat.length < 4) return;
  ctx.beginPath();
  ctx.moveTo(toX(flat[0]), toY(flat[1]));
  for (let i = 2; i < flat.length; i += 2) {
    ctx.lineTo(toX(flat[i]), toY(flat[i + 1]));
  }
  if (close) ctx.closePath();
}

export function createBlueprintLoader(canvas) {
  const ctx = canvas.getContext('2d');
  let raf = 0;
  let active = true;
  let progress = 0;
  let displayProgress = 0;
  let startTime = performance.now();
  const [minX, maxX, minZ, maxZ] = blueprintData.bounds;
  const worldW = maxX - minX;
  const worldH = maxZ - minZ;

  // Precompute bounding centers for radial reveal glow
  const buildingMeta = blueprintData.buildings.map(([flat, hero], idx) => {
    let sx = 0, sz = 0, n = flat.length / 2;
    for (let i = 0; i < flat.length; i += 2) { sx += flat[i]; sz += flat[i + 1]; }
    const cx = sx / n, cz = sz / n;
    const dist = Math.hypot(cx / 460, (cz - 20) / 560);
    return { flat, hero, cx, cz, dist, phase: (idx * 0.6180339) % 1 };
  });

  function resize() {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    const w = canvas.clientWidth || window.innerWidth;
    const h = canvas.clientHeight || window.innerHeight;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    return { w, h };
  }

  function render(now) {
    if (!active) return;
    const { w, h } = resize();
    const t = (now - startTime) * 0.001;
    displayProgress += (progress - displayProgress) * 0.085;

    ctx.clearRect(0, 0, w, h);

    // Subtle deep obsidian background gradient
    const bg = ctx.createRadialGradient(w * 0.5, h * 0.44, Math.min(w, h) * 0.08, w * 0.5, h * 0.46, Math.max(w, h) * 0.68);
    bg.addColorStop(0, '#121620');
    bg.addColorStop(0.55, '#0d1018');
    bg.addColorStop(1, '#07090e');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Isometric-leaning top-down projection centered cleanly
    const pad = Math.min(w, h) * 0.06;
    const fitScale = Math.min((w - pad * 2) / (worldW * 0.92), (h - pad * 2 - 90) / (worldH * 0.9));
    const centerX = w * 0.5;
    const centerY = h * 0.455;
    const toX = x => centerX + x * fitScale;
    const toY = z => centerY + (z - 10) * fitScale;

    // Subtle architectural grid
    ctx.save();
    ctx.strokeStyle = 'rgba(130, 155, 195, 0.045)';
    ctx.lineWidth = 1;
    const gridStep = 144;
    for (let x = Math.floor(minX / gridStep) * gridStep; x <= maxX; x += gridStep) {
      ctx.beginPath();
      ctx.moveTo(toX(x), toY(minZ));
      ctx.lineTo(toX(x), toY(maxZ));
      ctx.stroke();
    }
    for (let z = Math.floor(minZ / gridStep) * gridStep; z <= maxZ; z += gridStep) {
      ctx.beginPath();
      ctx.moveTo(toX(minX), toY(z));
      ctx.lineTo(toX(maxX), toY(z));
      ctx.stroke();
    }
    ctx.restore();

    // Subtle scanning wave radius moving outward with progress + idle breathing
    const scanDist = 0.2 + displayProgress * 1.15 + Math.sin(t * 0.7) * 0.04;

    // Roads
    ctx.save();
    for (const [flat, major] of blueprintData.roads) {
      drawPoly(ctx, flat, toX, toY, false);
      ctx.strokeStyle = major ? 'rgba(155, 178, 212, 0.19)' : 'rgba(130, 150, 185, 0.10)';
      ctx.lineWidth = major ? 1.15 : 0.75;
      ctx.stroke();
    }
    ctx.restore();

    // Water bodies (Xingqing Lake + campus pools)
    ctx.save();
    for (const flat of blueprintData.water) {
      drawPoly(ctx, flat, toX, toY, true);
      ctx.fillStyle = 'rgba(92, 165, 225, 0.07)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(130, 195, 245, 0.26)';
      ctx.lineWidth = 1;
      ctx.stroke();
    }
    ctx.restore();

    // Sports fields & track
    ctx.save();
    for (const flat of blueprintData.pitches) {
      drawPoly(ctx, flat, toX, toY, true);
      ctx.strokeStyle = 'rgba(170, 192, 220, 0.22)';
      ctx.lineWidth = 0.9;
      ctx.stroke();
    }
    ctx.restore();

    // Plazas
    ctx.save();
    for (const flat of blueprintData.plazas) {
      drawPoly(ctx, flat, toX, toY, true);
      ctx.fillStyle = 'rgba(220, 232, 250, 0.04)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(200, 215, 240, 0.18)';
      ctx.lineWidth = 0.9;
      ctx.stroke();
    }
    ctx.restore();

    // Buildings — faint base CAD lines + progressive lit hero outlines
    ctx.save();
    for (const b of buildingMeta) {
      const lit = Math.max(0, Math.min(1, (scanDist - b.dist * 0.82) * 2.2));
      const pulse = 0.5 + 0.5 * Math.sin(t * 1.9 + b.phase * Math.PI * 2);
      const isWave = Math.abs(b.dist * 0.82 - scanDist) < 0.12;
      drawPoly(ctx, b.flat, toX, toY, true);

      if (b.hero) {
        const fillAlpha = 0.03 + lit * 0.075 + (isWave ? 0.045 : 0);
        const strokeAlpha = 0.16 + lit * 0.52 + pulse * lit * 0.14 + (isWave ? 0.25 : 0);
        ctx.fillStyle = isWave
          ? `rgba(242, 162, 184, ${fillAlpha.toFixed(3)})`
          : `rgba(218, 228, 248, ${fillAlpha.toFixed(3)})`;
        ctx.fill();
        ctx.strokeStyle = isWave
          ? `rgba(255, 194, 212, ${Math.min(1, strokeAlpha).toFixed(3)})`
          : `rgba(224, 234, 252, ${Math.min(0.95, strokeAlpha).toFixed(3)})`;
        ctx.lineWidth = lit > 0.45 ? 1.25 : 0.85;
        ctx.stroke();
      } else {
        const strokeAlpha = 0.08 + lit * 0.24 + (isWave ? 0.16 : 0);
        ctx.fillStyle = `rgba(160, 182, 215, ${(0.015 + lit * 0.025).toFixed(3)})`;
        ctx.fill();
        ctx.strokeStyle = `rgba(168, 190, 224, ${strokeAlpha.toFixed(3)})`;
        ctx.lineWidth = 0.72;
        ctx.stroke();
      }
    }
    ctx.restore();

    // Soft radial vignette mask matching reference screenshot 1
    const vig = ctx.createRadialGradient(w * 0.5, h * 0.45, Math.min(w, h) * 0.24, w * 0.5, h * 0.45, Math.max(w, h) * 0.58);
    vig.addColorStop(0, 'rgba(7, 9, 14, 0)');
    vig.addColorStop(0.68, 'rgba(7, 9, 14, 0.36)');
    vig.addColorStop(1, 'rgba(7, 9, 14, 0.94)');
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, w, h);

    // Subtle landmark ping dots for Library, Main Hall, North Axis, South Gate
    const anchors = [
      { x: 0, z: 18, name: '钱学森图书馆' },
      { x: 0, z: 185, name: '主楼' },
      { x: 0, z: -260, name: '北轴' },
      { x: 0, z: 580, name: '南门' },
    ];
    for (const a of anchors) {
      const px = toX(a.x), py = toY(a.z);
      const r = 3 + (Math.sin(t * 2.4 + a.z * 0.02) * 0.5 + 0.5) * 4;
      ctx.beginPath();
      ctx.arc(px, py, r + 4, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(242, 162, 184, ${(0.2 + displayProgress * 0.35).toFixed(3)})`;
      ctx.lineWidth = 1;
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(px, py, 2.2, 0, Math.PI * 2);
      ctx.fillStyle = '#ffe5ed';
      ctx.fill();
    }

    raf = requestAnimationFrame(render);
  }

  raf = requestAnimationFrame(render);

  return {
    setProgress(value) {
      progress = Math.max(progress, Math.max(0, Math.min(1, value)));
    },
    stop() {
      active = false;
      cancelAnimationFrame(raf);
    },
  };
}

// Create a reusable ground-level blueprint texture so unstreamed areas NEVER look like empty void.
export function createCampusBaseTexture(size = 1024) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = size;
  const ctx = canvas.getContext('2d');
  const [minX, maxX, minZ, maxZ] = blueprintData.bounds;
  const w = maxX - minX, h = maxZ - minZ;
  const toX = x => ((x - minX) / w) * size;
  const toY = z => ((z - minZ) / h) * size;

  ctx.fillStyle = '#2d3a2c';
  ctx.fillRect(0, 0, size, size);

  // Soft grid lines
  ctx.strokeStyle = 'rgba(200, 220, 195, 0.08)';
  ctx.lineWidth = 1;
  for (let x = Math.floor(minX / 144) * 144; x <= maxX; x += 144) {
    ctx.beginPath(); ctx.moveTo(toX(x), 0); ctx.lineTo(toX(x), size); ctx.stroke();
  }
  for (let z = Math.floor(minZ / 144) * 144; z <= maxZ; z += 144) {
    ctx.beginPath(); ctx.moveTo(0, toY(z)); ctx.lineTo(size, toY(z)); ctx.stroke();
  }

  for (const [flat, major] of blueprintData.roads) {
    drawPoly(ctx, flat, toX, toY, false);
    ctx.strokeStyle = major ? '#585d63' : '#4a4f54';
    ctx.lineWidth = major ? 7 : 3.5;
    ctx.stroke();
  }
  for (const flat of blueprintData.water) {
    drawPoly(ctx, flat, toX, toY, true);
    ctx.fillStyle = '#405d6e';
    ctx.fill();
  }
  for (const flat of blueprintData.pitches) {
    drawPoly(ctx, flat, toX, toY, true);
    ctx.fillStyle = '#4a6b42';
    ctx.fill();
    ctx.strokeStyle = '#9a4f48';
    ctx.lineWidth = 2;
    ctx.stroke();
  }
  for (const [flat, hero] of blueprintData.buildings) {
    drawPoly(ctx, flat, toX, toY, true);
    ctx.fillStyle = hero ? '#787e85' : '#63686f';
    ctx.fill();
    ctx.strokeStyle = 'rgba(210, 218, 225, 0.35)';
    ctx.lineWidth = 1;
    ctx.stroke();
  }
  return { canvas, bounds: blueprintData.bounds };
}

// Live interactive corner mini-map centered smoothly on player (radar-style with real OSM + tile status).
export function createMinimap(canvas, options) {
  const ctx = canvas.getContext('2d');

  canvas.addEventListener('click', () => options.onJumpPoint?.(0, 0));

  return {
    draw({ cameraPos, yaw, cells, cellSize = 144, landmarks = [], currentCamera = '' }) {
      const dpr = Math.min(devicePixelRatio || 1, 2);
      const w = canvas.clientWidth || 210;
      const h = canvas.clientHeight || 132;
      if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
        canvas.width = Math.round(w * dpr);
        canvas.height = Math.round(h * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }
      ctx.clearRect(0, 0, w, h);

      // Soft warm-slate architectural ground matching reference corner minimap elegance
      ctx.fillStyle = '#1b222c';
      ctx.fillRect(0, 0, w, h);

      const cx = cameraPos ? cameraPos.x : 0;
      const cz = cameraPos ? cameraPos.z : 0;
      const span = 290;
      const fit = Math.max(w, h) / span;
      const toX = x => w * 0.5 + (x - cx) * fit;
      const toY = z => h * 0.5 + (z - cz) * fit;

      // Tile streaming coverage
      if (cells) {
        const paint = (id, fill, stroke) => {
          const [tx, ty] = id.split('/').map(Number);
          const px = toX(tx * cellSize), py = toY(-(ty + 1) * cellSize);
          ctx.fillStyle = fill;
          ctx.fillRect(px, py, cellSize * fit, cellSize * fit);
          if (stroke) {
            ctx.strokeStyle = stroke;
            ctx.lineWidth = 0.7;
            ctx.strokeRect(px, py, cellSize * fit, cellSize * fit);
          }
        };
        for (const id of cells.loaded || []) paint(id, 'rgba(104, 211, 145, 0.14)', 'rgba(104, 211, 145, 0.28)');
        for (const id of cells.pending || []) paint(id, 'rgba(243, 166, 188, 0.18)', 'rgba(243, 166, 188, 0.44)');
      }

      // Pitches
      for (const flat of blueprintData.pitches) {
        drawPoly(ctx, flat, toX, toY, true);
        ctx.fillStyle = 'rgba(72, 138, 86, 0.34)';
        ctx.fill();
        ctx.strokeStyle = 'rgba(205, 118, 110, 0.45)';
        ctx.lineWidth = 1;
        ctx.stroke();
      }

      // Water
      for (const flat of blueprintData.water) {
        drawPoly(ctx, flat, toX, toY, true);
        ctx.fillStyle = 'rgba(70, 152, 224, 0.38)';
        ctx.fill();
      }

      // Roads
      for (const [flat, major] of blueprintData.roads) {
        drawPoly(ctx, flat, toX, toY, false);
        ctx.strokeStyle = major ? 'rgba(195, 208, 226, 0.45)' : 'rgba(155, 170, 192, 0.24)';
        ctx.lineWidth = major ? 3.2 : 1.5;
        ctx.stroke();
      }

      // Buildings
      for (const [flat, hero] of blueprintData.buildings) {
        drawPoly(ctx, flat, toX, toY, true);
        ctx.fillStyle = hero ? 'rgba(220, 228, 240, 0.32)' : 'rgba(155, 168, 188, 0.19)';
        ctx.fill();
        ctx.strokeStyle = hero ? 'rgba(240, 245, 255, 0.55)' : 'rgba(170, 182, 200, 0.26)';
        ctx.lineWidth = 0.7;
        ctx.stroke();
      }

      // Landmark beacons (pinned to radar edge when out of frame!)
      for (const lm of landmarks) {
        let px = toX(lm.x), py = toY(lm.z);
        const active = lm.id === currentCamera;
        if (!active && (px < 4 || px > w - 4 || py < 4 || py > h - 4)) continue;
        px = Math.max(8, Math.min(w - 8, px));
        py = Math.max(8, Math.min(h - 8, py));
        ctx.beginPath();
        ctx.arc(px, py, active ? 4.4 : 2.6, 0, Math.PI * 2);
        ctx.fillStyle = active ? '#ff98b7' : 'rgba(255, 255, 255, 0.7)';
        ctx.fill();
        if (active) {
          ctx.strokeStyle = '#ffffff';
          ctx.lineWidth = 1.2;
          ctx.stroke();
        }
      }

      // Player heading cone + crisp dark arrow badge
      const px = w * 0.5, py = h * 0.5;
      const angle = Math.atan2(-Math.cos(yaw), -Math.sin(yaw));
      ctx.save();
      ctx.translate(px, py);
      ctx.rotate(angle);
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, 26, -0.5, 0.5);
      ctx.closePath();
      const grad = ctx.createRadialGradient(0, 0, 2, 0, 0, 26);
      grad.addColorStop(0, 'rgba(243, 166, 188, 0.5)');
      grad.addColorStop(1, 'rgba(243, 166, 188, 0)');
      ctx.fillStyle = grad;
      ctx.fill();
      ctx.beginPath();
      ctx.arc(0, 0, 6.2, 0, Math.PI * 2);
      ctx.fillStyle = '#0f131b';
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.9)';
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(4.2, 0);
      ctx.lineTo(-2.5, -2.8);
      ctx.lineTo(-1.2, 0);
      ctx.lineTo(-2.5, 2.8);
      ctx.closePath();
      ctx.fillStyle = '#ff98b7';
      ctx.fill();
      ctx.restore();
    },
  };
}

// Interactive fullscreen campus map with zoom/pan, real building labels, live tile heatmap & teleport.
export function createFullMap(canvas, options) {
  const ctx = canvas.getContext('2d');
  const baseBounds = [-560, 560, -680, 680];
  let zoom = 1.0;
  let panX = 0;
  let panZ = 0;
  let dragging = false;
  let moved = false;
  let lastX = 0;
  let lastY = 0;
  let latestPayload = null;
  let hoveredLabel = null;
  const labelHits = [];

  function metrics() {
    const w = canvas.clientWidth || 960;
    const h = canvas.clientHeight || 600;
    const worldW = baseBounds[1] - baseBounds[0];
    const worldH = baseBounds[3] - baseBounds[2];
    const fit = Math.min((w - 60) / worldW, (h - 60) / worldH) * zoom;
    const cx = w * 0.5;
    const cy = h * 0.5;
    const midX = (baseBounds[0] + baseBounds[1]) * 0.5 + panX;
    const midZ = (baseBounds[2] + baseBounds[3]) * 0.5 + panZ;
    return {
      w, h, fit,
      toX: x => cx + (x - midX) * fit,
      toY: z => cy + (z - midZ) * fit,
      fromX: px => midX + (px - cx) / fit,
      fromZ: py => midZ + (py - cy) / fit,
    };
  }

  function redraw() {
    if (!latestPayload) return;
    const { cameraPos, yaw, cells, cellSize = 144, currentCamera = '' } = latestPayload;
    const dpr = Math.min(devicePixelRatio || 1, 2);
    const { w, h, fit, toX, toY } = metrics();
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    // Subtle dark architectural slate background
    const bg = ctx.createRadialGradient(w * 0.5, h * 0.48, 80, w * 0.5, h * 0.5, Math.max(w, h) * 0.65);
    bg.addColorStop(0, '#161b26');
    bg.addColorStop(1, '#0b0e15');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Tile streaming coverage heatmap
    if (cells) {
      const paintCell = (id, fill, stroke) => {
        const [cx, cy] = id.split('/').map(Number);
        const x0 = cx * cellSize;
        const z0 = -(cy + 1) * cellSize;
        const px = toX(x0), py = toY(z0);
        const pw = cellSize * fit, ph = cellSize * fit;
        ctx.fillStyle = fill;
        ctx.fillRect(px, py, pw, ph);
        ctx.strokeStyle = stroke;
        ctx.lineWidth = 1;
        ctx.strokeRect(px, py, pw, ph);
      };
      for (const id of cells.loaded || []) paintCell(id, 'rgba(104, 211, 145, 0.08)', 'rgba(104, 211, 145, 0.22)');
      for (const id of cells.pending || []) paintCell(id, 'rgba(243, 166, 188, 0.14)', 'rgba(243, 166, 188, 0.42)');
    }

    // Roads
    for (const [flat, major] of blueprintData.roads) {
      drawPoly(ctx, flat, toX, toY, false);
      ctx.strokeStyle = major ? 'rgba(176, 194, 222, 0.34)' : 'rgba(145, 164, 194, 0.16)';
      ctx.lineWidth = Math.max(0.8, (major ? 4.5 : 2.1) * fit);
      ctx.stroke();
    }

    // Water bodies
    for (const flat of blueprintData.water) {
      drawPoly(ctx, flat, toX, toY, true);
      ctx.fillStyle = 'rgba(66, 146, 218, 0.28)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(125, 195, 250, 0.5)';
      ctx.lineWidth = 1;
      ctx.stroke();
    }

    // Pitches & running track
    for (const flat of blueprintData.pitches) {
      drawPoly(ctx, flat, toX, toY, true);
      ctx.fillStyle = 'rgba(84, 152, 92, 0.22)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(218, 128, 120, 0.52)';
      ctx.lineWidth = 1.2;
      ctx.stroke();
    }

    // Plazas
    for (const flat of blueprintData.plazas) {
      drawPoly(ctx, flat, toX, toY, true);
      ctx.fillStyle = 'rgba(220, 232, 250, 0.08)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(210, 224, 246, 0.26)';
      ctx.lineWidth = 1;
      ctx.stroke();
    }

    // Buildings (hero footprints glow subtly brighter)
    for (const [flat, hero] of blueprintData.buildings) {
      drawPoly(ctx, flat, toX, toY, true);
      ctx.fillStyle = hero ? 'rgba(216, 226, 244, 0.24)' : 'rgba(138, 154, 182, 0.13)';
      ctx.fill();
      ctx.strokeStyle = hero ? 'rgba(238, 244, 255, 0.54)' : 'rgba(160, 176, 205, 0.24)';
      ctx.lineWidth = hero ? 1.15 : 0.7;
      ctx.stroke();
    }

    // Named landmark labels (with hover & active highlight)
    labelHits.length = 0;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (const lm of CAMPUS_LABELS) {
      if (!lm.major && zoom < 1.15) continue;
      const px = toX(lm.x), py = toY(lm.z);
      if (px < -40 || px > w + 40 || py < -20 || py > h + 20) continue;
      const active = lm.camera && lm.camera === currentCamera;
      const hover = hoveredLabel === lm.id;
      const fontSize = lm.major ? Math.max(11, Math.min(14, 11.5 * Math.sqrt(zoom))) : 10.5;
      ctx.font = `${lm.major || hover ? '650' : '500'} ${fontSize.toFixed(1)}px "Microsoft YaHei UI", system-ui, sans-serif`;
      const tw = ctx.measureText(lm.name).width;
      const bw = tw + 14, bh = fontSize + 8;
      labelHits.push({ lm, x0: px - bw / 2, y0: py - bh / 2, x1: px + bw / 2, y1: py + bh / 2 });

      ctx.fillStyle = hover
        ? 'rgba(243, 166, 188, 0.92)'
        : active
        ? 'rgba(243, 166, 188, 0.28)'
        : lm.major
        ? 'rgba(16, 21, 32, 0.80)'
        : 'rgba(14, 18, 26, 0.65)';
      ctx.beginPath();
      ctx.roundRect(px - bw / 2, py - bh / 2, bw, bh, bh / 2);
      ctx.fill();
      ctx.strokeStyle = hover || active ? 'rgba(243, 166, 188, 0.88)' : 'rgba(255, 255, 255, 0.16)';
      ctx.lineWidth = hover ? 1.5 : 0.9;
      ctx.stroke();

      ctx.fillStyle = hover ? '#1a1118' : active ? '#ffe8ef' : lm.major ? '#f4f7fc' : 'rgba(220, 228, 244, 0.88)';
      ctx.fillText(lm.name, px, py + 0.5);
    }

    // Player heading arrow (rose-pink inspired by NEYC Online map!)
    if (cameraPos) {
      const px = toX(cameraPos.x), py = toY(cameraPos.z);
      const angle = Math.atan2(-Math.cos(yaw), -Math.sin(yaw));
      ctx.save();
      ctx.translate(px, py);
      ctx.rotate(angle);
      // Soft directional cone
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, 44, -0.5, 0.5);
      ctx.closePath();
      const grad = ctx.createRadialGradient(0, 0, 3, 0, 0, 44);
      grad.addColorStop(0, 'rgba(243, 166, 188, 0.45)');
      grad.addColorStop(1, 'rgba(243, 166, 188, 0)');
      ctx.fillStyle = grad;
      ctx.fill();
      // Crisp directional triangle
      ctx.beginPath();
      ctx.moveTo(11, 0);
      ctx.lineTo(-7, -7);
      ctx.lineTo(-4, 0);
      ctx.lineTo(-7, 7);
      ctx.closePath();
      ctx.fillStyle = '#ff98b7';
      ctx.fill();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.restore();
    }

    // Compass & scale bar (positioned top-right cleanly clear of floating legend pill)
    ctx.fillStyle = 'rgba(235, 242, 255, 0.78)';
    ctx.font = '650 12px system-ui, sans-serif';
    ctx.textAlign = 'right';
    ctx.fillText('↑ N', w - 24, 28);
    const barPx = 100 * fit;
    ctx.strokeStyle = 'rgba(235, 242, 255, 0.62)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(w - 24 - barPx, 46);
    ctx.lineTo(w - 24, 46);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(w - 24 - barPx, 42);
    ctx.lineTo(w - 24 - barPx, 50);
    ctx.moveTo(w - 24, 42);
    ctx.lineTo(w - 24, 50);
    ctx.stroke();
    ctx.font = '500 11px system-ui, sans-serif';
    ctx.textAlign = 'right';
    ctx.fillText('100 m', w - 24, 61);
  }

  canvas.addEventListener('pointerdown', e => {
    dragging = true; moved = false;
    lastX = e.clientX; lastY = e.clientY;
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove', e => {
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    if (dragging) {
      const dx = e.clientX - lastX, dy = e.clientY - lastY;
      if (Math.hypot(dx, dy) > 3) moved = true;
      lastX = e.clientX; lastY = e.clientY;
      const { fit } = metrics();
      panX -= dx / fit;
      panZ -= dy / fit;
      redraw();
      return;
    }
    let found = null;
    for (const h of labelHits) {
      if (mx >= h.x0 && mx <= h.x1 && my >= h.y0 && my <= h.y1) { found = h.lm.id; break; }
    }
    if (found !== hoveredLabel) {
      hoveredLabel = found;
      canvas.style.cursor = found ? 'pointer' : 'crosshair';
      redraw();
    }
  });
  canvas.addEventListener('pointerup', e => {
    const wasDrag = moved;
    dragging = false; moved = false;
    if (wasDrag) return;
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    for (const h of labelHits) {
      if (mx >= h.x0 && mx <= h.x1 && my >= h.y0 && my <= h.y1) {
        if (h.lm.camera) options.onSelectLandmark?.(h.lm.camera);
        else options.onJumpPoint?.(h.lm.x, h.lm.z);
        return;
      }
    }
    const { fromX, fromZ } = metrics();
    options.onJumpPoint?.(fromX(mx), fromZ(my));
  });
  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.16 : 0.86;
    zoom = Math.max(0.75, Math.min(4.2, zoom * factor));
    redraw();
  }, { passive: false });

  return {
    draw(payload) {
      latestPayload = payload;
      redraw();
    },
    centerOn(pos) {
      if (!pos) return;
      panX = pos.x;
      panZ = pos.z;
      zoom = Math.max(zoom, 1.35);
      redraw();
    },
    resetView() {
      zoom = 1.0; panX = 0; panZ = 0;
      redraw();
    },
  };
}
