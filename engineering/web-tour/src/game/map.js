// Interactive Spatiotemporal Campus Map with Archaeological Layer overlays.
import { BLUEPRINT_DATA, CAMPUS_LABELS } from '../library-blueprint.js';

// Stylized archaeological zones in Three.js campus coords (+X East, +Z South, -Z North)
const ARCHAEOLOGY_ZONES = [
  {
    id: 'tang-xingqing',
    label: '唐 · 兴庆宫遗址 (714)',
    sub: '花萼相辉楼 · 勤政务本楼',
    color: 'rgba(216, 138, 72, 0.20)',
    stroke: 'rgba(235, 174, 112, 0.72)',
    poly: [-380, -760, 380, -760, 380, -470, -380, -470],
    cx: 0, cz: -615,
  },
  {
    id: 'daozheng-changle',
    label: '唐 · 道政坊 / 常乐坊',
    sub: '今兴庆校区主校园所在',
    color: 'rgba(182, 146, 94, 0.12)',
    stroke: 'rgba(218, 184, 130, 0.52)',
    poly: [-420, -455, 360, -455, 360, 560, -420, 560],
    cx: -30, cz: 30,
  },
  {
    id: 'tang-east-market',
    label: '唐 · 东市方向',
    sub: '长安两大官市之一',
    color: 'rgba(130, 168, 198, 0.14)',
    stroke: 'rgba(155, 196, 228, 0.56)',
    poly: [-610, -360, -430, -360, -430, 260, -610, 260],
    cx: -520, cz: -50,
  },
  {
    id: 'tang-jiacheng',
    label: '唐 · 夹城与春明门轴',
    sub: '皇家复道遗迹',
    color: 'rgba(196, 108, 108, 0.14)',
    stroke: 'rgba(224, 136, 136, 0.62)',
    poly: [375, -520, 495, -520, 495, 420, 375, 420],
    cx: 435, cz: -50,
  },
  {
    id: 'yanzhi-slope',
    label: '胭脂坡 · 明秦王府墓葬带',
    sub: '南区缓坡地貌',
    color: 'rgba(164, 120, 178, 0.16)',
    stroke: 'rgba(202, 164, 214, 0.62)',
    poly: [-240, 340, 280, 340, 280, 620, -240, 620],
    cx: 20, cz: 480,
  },
  {
    id: 'xipan-gully',
    label: '西畔沟旧址',
    sub: '1955 勘校地形沟壑',
    color: 'rgba(92, 165, 185, 0.18)',
    stroke: 'rgba(130, 206, 224, 0.68)',
    poly: [-110, -145, 90, -145, 110, 65, -90, 65],
    cx: 0, cz: -40,
  },
];

function drawPoly(ctx, flat, toX, toY, close = true) {
  if (flat.length < 4) return;
  ctx.beginPath();
  ctx.moveTo(toX(flat[0]), toY(flat[1]));
  for (let i = 2; i < flat.length; i += 2) {
    ctx.lineTo(toX(flat[i]), toY(flat[i + 1]));
  }
  if (close) ctx.closePath();
}

export function createSpatiotemporalMap(canvas, { onSelectPuzzle, onSelectSupply, onJumpWorld }) {
  const ctx = canvas.getContext('2d');
  let zoom = 1.05;
  let panX = 0;
  let panZ = 20;
  let showArchaeology = false;
  let dragging = false;
  let dragStart = null;
  let dragMoved = false;
  let hovered = null;
  let latestData = null;

  const [minX, maxX, minZ, maxZ] = BLUEPRINT_DATA.bounds;
  const worldW = maxX - minX;
  const worldH = maxZ - minZ;

  function metrics() {
    const w = canvas.clientWidth || 800;
    const h = canvas.clientHeight || 540;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    const baseScale = Math.min((w - 56) / worldW, (h - 56) / worldH) * zoom;
    const toX = wx => w * 0.5 + (wx - panX) * baseScale;
    const toY = wz => h * 0.5 + (wz - panZ) * baseScale;
    const toWorld = (sx, sy) => [(sx - w * 0.5) / baseScale + panX, (sy - h * 0.5) / baseScale + panZ];
    return { w, h, baseScale, toX, toY, toWorld };
  }

  function render(data = latestData) {
    if (!data) return;
    latestData = data;
    const { w, h, toX, toY } = metrics();
    ctx.clearRect(0, 0, w, h);

    // Archival dark slate paper background
    const bg = ctx.createRadialGradient(w * 0.5, h * 0.48, 30, w * 0.5, h * 0.5, Math.max(w, h) * 0.72);
    bg.addColorStop(0, '#171920');
    bg.addColorStop(1, '#0c0d11');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Architectural grid
    ctx.strokeStyle = 'rgba(216, 164, 92, 0.05)';
    ctx.lineWidth = 1;
    for (let x = -600; x <= 600; x += 120) {
      ctx.beginPath(); ctx.moveTo(toX(x), 0); ctx.lineTo(toX(x), h); ctx.stroke();
    }
    for (let z = -720; z <= 720; z += 120) {
      ctx.beginPath(); ctx.moveTo(0, toY(z)); ctx.lineTo(w, toY(z)); ctx.stroke();
    }

    // Archaeological layers (underneath buildings so campus layout stays legible)
    if (showArchaeology) {
      ctx.save();
      for (const z of ARCHAEOLOGY_ZONES) {
        drawPoly(ctx, z.poly, toX, toY, true);
        ctx.fillStyle = z.color;
        ctx.fill();
        ctx.setLineDash([6, 4]);
        ctx.strokeStyle = z.stroke;
        ctx.lineWidth = 1.4;
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.font = '600 12px "Noto Serif SC", Georgia, serif';
        ctx.fillStyle = z.stroke;
        ctx.textAlign = 'center';
        ctx.fillText(z.label, toX(z.cx), toY(z.cz));
        ctx.font = '10px sans-serif';
        ctx.fillStyle = 'rgba(242, 234, 220, 0.65)';
        ctx.fillText(z.sub, toX(z.cx), toY(z.cz) + 15);
      }
      ctx.restore();
    }

    // Roads
    ctx.save();
    for (const [flat, major] of BLUEPRINT_DATA.roads) {
      drawPoly(ctx, flat, toX, toY, false);
      ctx.strokeStyle = major ? 'rgba(216, 198, 170, 0.24)' : 'rgba(180, 175, 165, 0.11)';
      ctx.lineWidth = major ? 1.5 : 0.8;
      ctx.stroke();
    }
    ctx.restore();

    // Water
    for (const flat of BLUEPRINT_DATA.water) {
      drawPoly(ctx, flat, toX, toY, true);
      ctx.fillStyle = 'rgba(84, 148, 196, 0.16)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(116, 182, 224, 0.34)';
      ctx.lineWidth = 1;
      ctx.stroke();
    }

    // Buildings
    for (const [flat, hero] of BLUEPRINT_DATA.buildings) {
      drawPoly(ctx, flat, toX, toY, true);
      ctx.fillStyle = hero ? 'rgba(216, 164, 92, 0.14)' : 'rgba(170, 178, 192, 0.08)';
      ctx.fill();
      ctx.strokeStyle = hero ? 'rgba(216, 164, 92, 0.42)' : 'rgba(170, 178, 192, 0.16)';
      ctx.lineWidth = hero ? 1.1 : 0.7;
      ctx.stroke();
    }

    // Landmark labels
    ctx.save();
    ctx.font = '500 10px sans-serif';
    ctx.textAlign = 'center';
    for (const lb of CAMPUS_LABELS) {
      if (!lb.major && zoom < 1.35) continue;
      ctx.fillStyle = 'rgba(232, 224, 210, 0.48)';
      ctx.fillText(lb.name, toX(lb.x), toY(lb.z) + 3);
    }
    ctx.restore();

    // Supply points (golden diamonds)
    for (const s of data.supplies || []) {
      const sx = toX(s.x), sy = toY(s.z);
      const isHov = hovered?.kind === 'supply' && hovered.item.id === s.id;
      ctx.save();
      ctx.translate(sx, sy);
      ctx.rotate(Math.PI / 4);
      const sz = isHov ? 6.5 : 4.8;
      ctx.fillStyle = s.visitedToday ? 'rgba(120, 130, 142, 0.7)' : 'rgba(232, 185, 102, 0.9)';
      ctx.strokeStyle = '#0d0e11';
      ctx.lineWidth = 1.5;
      ctx.fillRect(-sz, -sz, sz * 2, sz * 2);
      ctx.strokeRect(-sz, -sz, sz * 2, sz * 2);
      ctx.restore();
    }

    // Puzzle nodes
    for (const p of data.puzzles || []) {
      const sx = toX(p.x), sy = toY(p.z);
      const isHov = hovered?.kind === 'puzzle' && hovered.item.id === p.id;
      const isActive = data.activePuzzleId === p.id;
      const r = isHov || isActive ? 9 : 7;

      if (isActive) {
        ctx.beginPath();
        ctx.arc(sx, sy, r + 6, 0, Math.PI * 2);
        ctx.strokeStyle = 'rgba(216, 164, 92, 0.65)';
        ctx.lineWidth = 1.6;
        ctx.stroke();
      }

      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      if (p.completed) {
        ctx.fillStyle = '#4cd396';
      } else if (!p.unlocked) {
        ctx.fillStyle = 'rgba(90, 94, 104, 0.72)';
      } else {
        ctx.fillStyle = p.chapterColor || '#d8a45c';
      }
      ctx.fill();
      ctx.strokeStyle = '#0e0f13';
      ctx.lineWidth = 2;
      ctx.stroke();

      // Inner dot or star count
      ctx.fillStyle = '#0e0f13';
      ctx.font = 'bold 9px monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(p.completed ? '✓' : p.type === 'C' ? 'T' : p.type === 'CREATE' ? '✦' : '◎', sx, sy + 0.5);
    }

    // Player arrow
    if (data.playerPos) {
      const px = toX(data.playerPos[0]);
      const py = toY(data.playerPos[2]);
      ctx.save();
      ctx.translate(px, py);
      ctx.rotate(-(data.playerYaw || 0));
      // Radar cone
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, 26, -Math.PI * 0.72, -Math.PI * 0.28);
      ctx.closePath();
      ctx.fillStyle = 'rgba(243, 166, 188, 0.24)';
      ctx.fill();
      // Player dot
      ctx.beginPath();
      ctx.arc(0, 0, 5.2, 0, Math.PI * 2);
      ctx.fillStyle = '#f3a6bc';
      ctx.fill();
      ctx.strokeStyle = '#fff';
      ctx.lineWidth = 1.8;
      ctx.stroke();
      ctx.restore();
    }

    // Hover tooltip
    if (hovered) {
      const sx = toX(hovered.item.x);
      const sy = toY(hovered.item.z);
      const title = hovered.kind === 'puzzle' ? hovered.item.title : `${hovered.item.name} · ${hovered.item.action}`;
      const sub = hovered.kind === 'puzzle'
        ? (hovered.item.completed ? `已冲洗 · ${'★'.repeat(hovered.item.stars || 1)} · 点击重访` : hovered.item.unlocked ? '点击前往此记忆机位' : '完成前一章解锁')
        : '点击前往补给点';
      ctx.save();
      ctx.font = '600 12px "Noto Serif SC", sans-serif';
      const tw = Math.max(ctx.measureText(title).width, ctx.measureText(sub).width) + 24;
      const bx = Math.min(w - tw - 12, Math.max(12, sx - tw / 2));
      const by = Math.max(12, sy - 54);
      ctx.fillStyle = 'rgba(16, 18, 24, 0.94)';
      ctx.strokeStyle = 'rgba(216, 164, 92, 0.55)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.roundRect(bx, by, tw, 40, 6);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = '#f2eadc';
      ctx.textAlign = 'left';
      ctx.fillText(title, bx + 12, by + 16);
      ctx.font = '11px sans-serif';
      ctx.fillStyle = 'rgba(216, 164, 92, 0.9)';
      ctx.fillText(sub, bx + 12, by + 32);
      ctx.restore();
    }

    // Archaeological legend note
    if (showArchaeology) {
      ctx.save();
      ctx.font = '11px "Noto Serif SC", serif';
      ctx.fillStyle = 'rgba(235, 198, 146, 0.72)';
      ctx.textAlign = 'left';
      ctx.fillText('考古地层：据《西安交通大学校园史迹图》重绘示意（非测绘）', 18, h - 16);
      ctx.restore();
    }
  }

  function pickAt(clientX, clientY) {
    if (!latestData) return null;
    const rect = canvas.getBoundingClientRect();
    const sx = clientX - rect.left;
    const sy = clientY - rect.top;
    const { toX, toY } = metrics();
    for (const p of latestData.puzzles || []) {
      if (Math.hypot(toX(p.x) - sx, toY(p.z) - sy) <= 13) return { kind: 'puzzle', item: p };
    }
    for (const s of latestData.supplies || []) {
      if (Math.hypot(toX(s.x) - sx, toY(s.z) - sy) <= 12) return { kind: 'supply', item: s };
    }
    return null;
  }

  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    zoom = Math.max(0.7, Math.min(3.8, zoom * (e.deltaY < 0 ? 1.16 : 0.86)));
    render();
  }, { passive: false });

  canvas.addEventListener('pointerdown', e => {
    dragging = true;
    dragMoved = false;
    dragStart = { x: e.clientX, y: e.clientY, panX, panZ };
    canvas.setPointerCapture?.(e.pointerId);
  });

  canvas.addEventListener('pointermove', e => {
    if (dragging && dragStart) {
      const dx = e.clientX - dragStart.x;
      const dy = e.clientY - dragStart.y;
      if (Math.hypot(dx, dy) > 4) dragMoved = true;
      const { baseScale } = metrics();
      panX = dragStart.panX - dx / baseScale;
      panZ = dragStart.panZ - dy / baseScale;
      render();
      return;
    }
    const next = pickAt(e.clientX, e.clientY);
    if (next?.item?.id !== hovered?.item?.id) {
      hovered = next;
      canvas.style.cursor = hovered ? 'pointer' : 'grab';
      render();
    }
  });

  canvas.addEventListener('pointerup', e => {
    if (!dragging) return;
    dragging = false;
    if (!dragMoved) {
      const hit = pickAt(e.clientX, e.clientY);
      if (hit?.kind === 'puzzle') {
        onSelectPuzzle?.(hit.item);
      } else if (hit?.kind === 'supply') {
        onSelectSupply?.(hit.item);
      } else {
        const rect = canvas.getBoundingClientRect();
        const { toWorld } = metrics();
        const [wx, wz] = toWorld(e.clientX - rect.left, e.clientY - rect.top);
        onJumpWorld?.(wx, wz);
      }
    }
  });

  return {
    render,
    setArchaeology(flag) {
      showArchaeology = Boolean(flag);
      render();
    },
    getArchaeology: () => showArchaeology,
    resetView() {
      zoom = 1.05;
      panX = 0;
      panZ = 20;
      render();
    },
  };
}
