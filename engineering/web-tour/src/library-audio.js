// Subtle synthesized Web Audio UI feedback — zero external audio files required.
export function createMenuAudio(isEnabled) {
  let ctx = null;

  function ensureContext() {
    if (!isEnabled()) return null;
    if (!ctx && (window.AudioContext || window.webkitAudioContext)) {
      try {
        ctx = new (window.AudioContext || window.webkitAudioContext)();
      } catch {
        return null;
      }
    }
    if (ctx?.state === 'suspended') {
      ctx.resume().catch(() => {});
    }
    return ctx;
  }

  function tone(freq, duration, gainPeak = 0.032, type = 'sine', slideTo = null) {
    const audio = ensureContext();
    if (!audio) return;
    const now = audio.currentTime;
    const osc = audio.createOscillator();
    const gain = audio.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);
    if (slideTo) osc.frequency.exponentialRampToValueAtTime(slideTo, now + duration);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(gainPeak, now + 0.006);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);
    osc.connect(gain);
    gain.connect(audio.destination);
    osc.start(now);
    osc.stop(now + duration + 0.01);
  }

  return {
    tab: () => tone(520, 0.065, 0.028, 'triangle', 680),
    click: () => tone(620, 0.048, 0.022, 'sine', 490),
    toggleOn: () => tone(480, 0.075, 0.026, 'sine', 740),
    toggleOff: () => tone(520, 0.07, 0.022, 'sine', 340),
    open: () => tone(360, 0.09, 0.028, 'triangle', 540),
    close: () => tone(460, 0.08, 0.022, 'triangle', 310),
    teleport: () => {
      tone(440, 0.09, 0.025, 'sine', 660);
      setTimeout(() => tone(660, 0.14, 0.024, 'sine', 880), 48);
    },
  };
}
