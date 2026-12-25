const KEY = 'xingqing-viewer-settings';
const defaults = {
  fov: 64, sensitivity: 85, preset: 'high', scale: 1, fps: 60,
  shadows: 'soft', fog: true, reflections: true, map: true,
};
const presets = {
  cinema: { scale: 1.25, shadows: 'fine', fog: true, reflections: true },
  high: { scale: 1, shadows: 'soft', fog: true, reflections: true },
  balanced: { scale: 0.85, shadows: 'near', fog: true, reflections: false },
};

export function bindSettings(apply, release) {
  const dialog = document.getElementById('settings');
  const entries = Object.keys(defaults).map(key => [key, document.getElementById(`set-${key}`)]);
  let current = { ...defaults };
  try {
    const saved = JSON.parse(localStorage.getItem(KEY));
    for (const [key, input] of entries) {
      if (typeof saved?.[key] !== typeof defaults[key]) continue;
      if (input instanceof HTMLSelectElement && !Array.from(input.options).some(option => option.value === String(saved[key]))) continue;
      if (input.type === 'range' && (saved[key] < Number(input.min) || saved[key] > Number(input.max))) continue;
      current[key] = saved[key];
    }
  } catch {}

  function commit() {
    for (const [key, field] of entries) {
      if (field.type === 'checkbox') field.checked = current[key];
      else field.value = current[key];
      if (key === 'fov') field.nextElementSibling.value = `${current[key]}°`;
      if (key === 'sensitivity') field.nextElementSibling.value = `${current[key]}%`;
    }
    try { localStorage.setItem(KEY, JSON.stringify(current)); } catch {}
    apply(current);
  }

  for (const [key, input] of entries) {
    input.addEventListener('input', () => {
      current[key] = input.type === 'checkbox' ? input.checked
        : typeof defaults[key] === 'number' ? Number(input.value) : input.value;
      if (key === 'preset' && presets[current.preset]) Object.assign(current, presets[current.preset]);
      else if (key in presets.high) current.preset = 'custom';
      commit();
    });
  }

  document.getElementById('settings-reset').addEventListener('click', () => {
    current = { ...defaults };
    commit();
  });
  commit();

  return {
    value: () => ({ ...current }),
    open() {
      if (dialog.open) return;
      release();
      dialog.showModal();
    },
  };
}
