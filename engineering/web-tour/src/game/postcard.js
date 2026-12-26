// Postcard Darkroom Studio: renders crisp 1080x1350 or 1080x1920 PNG postcards via Canvas2D.
export const POSTCARD_TEMPLATES = [
  { id: 'now-then', name: '旧影并置', desc: '历史旧照与此刻 3D 校园上下对照' },
  { id: 'archival', name: '复古底片', desc: '暗房胶片齿孔边框与手写注脚' },
  { id: 'seasonal', name: '校园四季', desc: '温润宣纸留白与印章落款' },
  { id: 'blank', name: '空白底片', desc: '全画幅留给此刻你拍下的交大' },
];

export const STICKER_CATALOG = [
  { id: 'st-1896', label: '1896 饮水思源', badge: '1896 · 思源' },
  { id: 'st-film', label: '时镜修复员', badge: '时镜 · 修复员' },
  { id: 'st-train', label: '西迁专列', badge: '1956 · 西迁专列' },
  { id: 'st-wutong', label: '金色梧桐', badge: '秋 · 梧桐道' },
  { id: 'st-sakura', label: '樱花微雨', badge: '春 · 樱花季' },
  { id: 'st-130', label: '百卅交大', badge: '1896–2026 百卅' },
  { id: 'st-canteen', label: '康桥烟火', badge: '康桥苑 · 小憩' },
  { id: 'st-bell', label: '图书馆钟声', badge: '钱图 · 钟声' },
];

function loadImg(src) {
  return new Promise(resolve => {
    if (!src) return resolve(null);
    const img = new Image();
    img.crossOrigin = 'anonymous';
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = src;
  });
}

function drawCover(ctx, img, x, y, w, h, radius = 0) {
  if (!img) {
    ctx.fillStyle = '#1b1d24';
    ctx.fillRect(x, y, w, h);
    return;
  }
  ctx.save();
  if (radius > 0) {
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, radius);
    ctx.clip();
  }
  const ir = img.width / img.height;
  const br = w / h;
  let dw = w, dh = h, dx = x, dy = y;
  if (ir > br) {
    dw = h * ir;
    dx = x - (dw - w) / 2;
  } else {
    dh = w / ir;
    dy = y - (dh - h) / 2;
  }
  ctx.drawImage(img, dx, dy, dw, dh);
  ctx.restore();
}

export async function renderPostcardCanvas(canvas, {
  template = 'now-then',
  format = 'square', // 'square' (1080x1350) | 'tall' (1080x1920)
  currentPhotoUrl = '',
  archivePhotoUrl = '',
  title = '西安交通大学 · 兴庆校区',
  year = '2026',
  note = '把此刻的光影，留给未来的某一天。',
  credit = '兴庆校区三维数字孪生 · 时镜',
  stickerId = 'st-1896',
} = {}) {
  const W = 1080;
  const H = format === 'tall' ? 1920 : 1350;
  canvas.width = W;
  canvas.height = H;
  const ctx = canvas.getContext('2d');

  const [curImg, oldImg] = await Promise.all([loadImg(currentPhotoUrl), loadImg(archivePhotoUrl)]);
  const isDark = template === 'archival';

  // Background paper / film stock
  if (isDark) {
    ctx.fillStyle = '#111216';
    ctx.fillRect(0, 0, W, H);
    // Film sprocket holes along left & right edges
    ctx.fillStyle = '#22242c';
    for (let y = 42; y < H - 40; y += 64) {
      ctx.beginPath(); ctx.roundRect(18, y, 22, 34, 5); ctx.fill();
      ctx.beginPath(); ctx.roundRect(W - 40, y, 22, 34, 5); ctx.fill();
    }
  } else if (template === 'seasonal') {
    const grd = ctx.createLinearGradient(0, 0, W, H);
    grd.addColorStop(0, '#f6efe4');
    grd.addColorStop(1, '#ede2d0');
    ctx.fillStyle = grd;
    ctx.fillRect(0, 0, W, H);
  } else {
    ctx.fillStyle = '#f3ece0';
    ctx.fillRect(0, 0, W, H);
  }

  const pad = isDark ? 76 : 64;
  const innerW = W - pad * 2;
  const photoTop = 86;
  const footerH = format === 'tall' ? 430 : 340;
  const photoAreaH = H - photoTop - footerH;

  // Header kicker
  ctx.fillStyle = isDark ? 'rgba(216, 164, 92, 0.82)' : 'rgba(116, 76, 44, 0.72)';
  ctx.font = '600 22px "JetBrains Mono", monospace';
  ctx.textAlign = 'left';
  ctx.fillText(`CHRONOLENS · XJTU · ${year}`, pad, 56);
  ctx.textAlign = 'right';
  ctx.fillText('1896 — 2026', W - pad, 56);

  // Photos
  if (template === 'now-then' && oldImg && curImg) {
    const gap = 22;
    const eachH = (photoAreaH - gap) / 2;
    drawCover(ctx, oldImg, pad, photoTop, innerW, eachH, 6);
    drawCover(ctx, curImg, pad, photoTop + eachH + gap, innerW, eachH, 6);
    // Subtle era badges on each frame
    const badge = (text, bx, by) => {
      ctx.fillStyle = 'rgba(13, 14, 17, 0.76)';
      ctx.beginPath(); ctx.roundRect(bx, by, 136, 36, 4); ctx.fill();
      ctx.fillStyle = '#f2eadc';
      ctx.font = '600 18px monospace';
      ctx.textAlign = 'center';
      ctx.fillText(text, bx + 68, by + 24);
    };
    badge(`旧影 · ${year}`, pad + 18, photoTop + 18);
    badge('此刻 · 2026', pad + 18, photoTop + eachH + gap + 18);
  } else {
    const primary = template === 'blank' ? (curImg || oldImg) : (curImg || oldImg);
    drawCover(ctx, primary, pad, photoTop, innerW, photoAreaH, isDark ? 4 : 8);
    if (template === 'archival') {
      ctx.strokeStyle = 'rgba(216, 164, 92, 0.45)';
      ctx.lineWidth = 2;
      ctx.strokeRect(pad, photoTop, innerW, photoAreaH);
    }
  }

  // Editorial typography footer
  const textY = photoTop + photoAreaH + 66;
  ctx.textAlign = 'left';
  ctx.fillStyle = isDark ? '#f2eadc' : '#1b1917';
  ctx.font = '700 44px "Noto Serif SC", "Songti SC", Georgia, serif';
  ctx.fillText(title, pad, textY);

  // Personal note (word-wrapped cleanly)
  ctx.fillStyle = isDark ? 'rgba(242, 234, 220, 0.82)' : 'rgba(42, 36, 30, 0.82)';
  ctx.font = '400 28px "Noto Serif SC", "Songti SC", serif';
  const cleanNote = (note || '').trim() || '把一张照片，放回它发生的地方。';
  const line1 = cleanNote.slice(0, 22);
  const line2 = cleanNote.slice(22, 44);
  ctx.fillText(line1, pad, textY + 62);
  if (line2) ctx.fillText(line2, pad, textY + 104);

  // Decorative brass divider
  const divY = H - 118;
  ctx.strokeStyle = isDark ? 'rgba(216, 164, 92, 0.35)' : 'rgba(138, 92, 54, 0.28)';
  ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.moveTo(pad, divY); ctx.lineTo(W - pad, divY); ctx.stroke();

  // Collectible stamp on right side
  const st = STICKER_CATALOG.find(s => s.id === stickerId);
  if (st) {
    ctx.save();
    ctx.translate(W - pad - 118, textY + 34);
    ctx.rotate(-0.08);
    ctx.strokeStyle = isDark ? 'rgba(216, 164, 92, 0.85)' : 'rgba(156, 54, 44, 0.82)';
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.roundRect(-102, -32, 204, 64, 8); ctx.stroke();
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.roundRect(-95, -25, 190, 50, 5); ctx.stroke();
    ctx.fillStyle = isDark ? '#e6be82' : '#9c362c';
    ctx.font = '700 22px "Noto Serif SC", serif';
    ctx.textAlign = 'center';
    ctx.fillText(st.badge, 0, 8);
    ctx.restore();
  }

  // Minimal clean footer credit
  ctx.textAlign = 'left';
  ctx.fillStyle = isDark ? 'rgba(242, 234, 220, 0.5)' : 'rgba(62, 54, 46, 0.55)';
  ctx.font = '400 19px sans-serif';
  ctx.fillText(`时镜 · 交大记忆  |  ${credit}`, pad, H - 68);
  ctx.textAlign = 'right';
  ctx.fillText('lsqkk.github.io/XJTU-model', W - pad, H - 68);

  return canvas.toDataURL('image/png');
}
