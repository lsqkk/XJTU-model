// Synthesized tactile camera & darkroom soundscape (Web Audio API, zero external files).
export function createGameAudio(isEnabled) {
  let ctx = null;

  function ensure() {
    if (!isEnabled()) return null;
    if (!ctx && (window.AudioContext || window.webkitAudioContext)) {
      try {
        ctx = new (window.AudioContext || window.webkitAudioContext)();
      } catch {
        return null;
      }
    }
    if (ctx?.state === 'suspended') ctx.resume().catch(() => {});
    return ctx;
  }

  function noiseBurst(duration, gainPeak, bandpassHz, q = 1.6, delay = 0) {
    const audio = ensure();
    if (!audio) return;
    const len = Math.max(1, Math.floor(audio.sampleRate * duration));
    const buf = audio.createBuffer(1, len, audio.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) {
      data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (len * 0.28));
    }
    const src = audio.createBufferSource();
    src.buffer = buf;
    const filter = audio.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.value = bandpassHz;
    filter.Q.value = q;
    const gain = audio.createGain();
    const t = audio.currentTime + delay;
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.linearRampToValueAtTime(gainPeak, t + 0.004);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + duration);
    src.connect(filter).connect(gain).connect(audio.destination);
    src.start(t);
  }

  function tone(freq, duration, gainPeak = 0.035, type = 'sine', slideTo = null, delay = 0) {
    const audio = ensure();
    if (!audio) return;
    const t = audio.currentTime + delay;
    const osc = audio.createOscillator();
    const gain = audio.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t);
    if (slideTo) osc.frequency.exponentialRampToValueAtTime(slideTo, t + duration);
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(gainPeak, t + 0.008);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + duration);
    osc.connect(gain).connect(audio.destination);
    osc.start(t);
    osc.stop(t + duration + 0.02);
  }

  return {
    // Crisp vintage mechanical SLR shutter + mirror slap + subtle film wind
    shutter() {
      noiseBurst(0.045, 0.22, 2400, 1.2, 0);
      tone(175, 0.045, 0.11, 'triangle', 75, 0);
      noiseBurst(0.055, 0.14, 1600, 1.8, 0.055);
      // Soft film advance whirr
      noiseBurst(0.16, 0.045, 950, 3.0, 0.14);
      tone(320, 0.12, 0.02, 'sawtooth', 410, 0.15);
    },
    // Soft optical focus-lock chime
    focusLock() {
      tone(740, 0.08, 0.032, 'sine', 987, 0);
      tone(987, 0.14, 0.026, 'sine', 1174, 0.055);
    },
    // Brass dial tick (era dial / lens ring)
    dialTick() {
      noiseBurst(0.018, 0.06, 3200, 2.4, 0);
      tone(880, 0.022, 0.018, 'triangle', 620, 0);
    },
    // Archival ink stamp thud + warm chord
    stamp() {
      tone(130, 0.11, 0.12, 'triangle', 58, 0);
      noiseBurst(0.05, 0.09, 680, 1.1, 0);
      tone(523.25, 0.35, 0.03, 'sine', null, 0.09);
      tone(659.25, 0.40, 0.028, 'sine', null, 0.14);
      tone(783.99, 0.48, 0.026, 'sine', null, 0.20);
    },
    // Gentle miss / adjust cue
    softMiss() {
      tone(340, 0.12, 0.03, 'sine', 260, 0);
    },
    // Supply point rest chime
    rest() {
      tone(440, 0.22, 0.028, 'sine', null, 0);
      tone(554.37, 0.28, 0.025, 'sine', null, 0.09);
      tone(659.25, 0.36, 0.025, 'sine', null, 0.18);
    },
    // UI paper flip / click
    flip() {
      noiseBurst(0.038, 0.05, 1900, 1.4, 0);
    },
    click() {
      tone(580, 0.04, 0.02, 'sine', 460, 0);
    },
  };
}
