// Camera pose & framing evaluation for A (Photo Alignment) and B (Present-Day Framing).
// Evaluates position proximity, gaze angle, and focal length (FOV) with gentle non-cheating guidance.

const RAD2DEG = 180 / Math.PI;

function normalize3(v) {
  const len = Math.hypot(v[0], v[1], v[2]) || 1;
  return [v[0] / len, v[1] / len, v[2] / len];
}

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

export function fovToFocalMm(fovDeg) {
  // 35mm full-frame vertical sensor height = 24mm
  const rad = (clamp(fovDeg, 15, 110) * Math.PI) / 180;
  return Math.round(12 / Math.tan(rad * 0.5));
}

export function focalMmToFov(mm) {
  return clamp((2 * Math.atan(12 / clamp(mm, 14, 120))) * RAD2DEG, 20, 88);
}

export function evaluatePose(pose, solution, { difficulty = 'standard', failCount = 0 } = {}) {
  if (!pose || !solution) {
    return {
      score: 100,
      passed: true,
      stars: 3,
      posScore: 1,
      dirScore: 1,
      fovScore: 1,
      dist: 0,
      angleDeg: 0,
      fovErr: 0,
      whisper: '构图已就绪 · 按下快门',
      locked: true,
    };
  }

  const diffMult = difficulty === 'casual' ? 1.38 : difficulty === 'photo' ? 0.88 : 1.08;
  const pityMult = failCount >= 3 ? 1.32 : failCount >= 2 ? 1.15 : 1.0;
  const tolScale = diffMult * pityMult;

  const posTol = Math.max(10, (solution.positionTolerance || 10) * tolScale * 1.45);
  const dirTol = Math.max(16, (solution.directionTolerance || 15) * tolScale * 1.2);
  const fovTol = Math.max(14, (solution.fovTolerance || 14) * tolScale * 1.25);

  const p = pose.position;
  const ps = solution.position;
  const dx = ps[0] - p[0];
  const dy = ps[1] - p[1];
  const dz = ps[2] - p[2];
  const dist = solution.ignoreHeight !== false ? Math.hypot(dx, dz) : Math.hypot(dx, dy, dz);

  // Target viewing direction
  const targetDir = normalize3([
    solution.lookAt[0] - ps[0],
    solution.lookAt[1] - ps[1],
    solution.lookAt[2] - ps[2],
  ]);
  const curDir = normalize3(pose.direction);
  const dot = clamp(curDir[0] * targetDir[0] + curDir[1] * targetDir[1] + curDir[2] * targetDir[2], -1, 1);
  const angleDeg = Math.acos(dot) * RAD2DEG;

  const targetFov = solution.fov || 50;
  const fovErr = Math.abs((pose.fov || 55) - targetFov);

  const posScore = clamp(1 - Math.max(0, dist - 2.5) / posTol, 0, 1);
  const dirScore = clamp(1 - Math.max(0, angleDeg - 3.0) / dirTol, 0, 1);
  const fovScore = clamp(1 - Math.max(0, fovErr - 3.5) / fovTol, 0, 1);

  const score = Math.round(100 * (0.42 * posScore + 0.38 * dirScore + 0.20 * fovScore));
  const passThreshold = difficulty === 'casual' ? 68 : 74;
  const passed = score >= passThreshold && dirScore >= 0.55 && fovScore >= 0.45;
  const stars = score >= 90 ? 3 : score >= 80 ? 2 : passed ? 1 : 0;

  // Compute gentle, non-cheating directional whisper
  let whisper = '构图已吻合 · 按下快门';
  if (!passed) {
    if (dist > posTol * 0.55) {
      // Check if player is facing roughly toward the target position
      const toSpot = normalize3([dx, 0, dz]);
      const curHoriz = normalize3([curDir[0], 0, curDir[2]]);
      const approachDot = toSpot[0] * curHoriz[0] + toSpot[2] * curHoriz[2];
      if (dist > 60) whisper = `距离记忆机位还有约 ${Math.round(dist)} 米，可跟随光标前往`;
      else if (approachDot > 0.5) whisper = '向前再靠近几步，建筑轮廓会更清晰';
      else if (approachDot < -0.5) whisper = '向后退几步，给画面留出更多呼吸感';
      else whisper = '微调站位，靠近发光的记忆锚点';
    } else if (angleDeg > dirTol * 0.45) {
      // Cross product Y determines left vs right turn
      const crossY = curDir[2] * targetDir[0] - curDir[0] * targetDir[2];
      const pitchDiff = targetDir[1] - curDir[1];
      if (Math.abs(pitchDiff) > 0.14 && Math.abs(pitchDiff) > Math.abs(crossY)) {
        whisper = pitchDiff > 0 ? '镜头微微向上抬起' : '镜头略微向下压低';
      } else {
        whisper = crossY > 0 ? '镜头慢慢向左转动' : '镜头慢慢向右转动';
      }
    } else if (fovErr > fovTol * 0.45) {
      whisper = pose.fov > targetFov ? '滚动滚轮拉近焦距（放大画面）' : '滚动滚轮拉远焦距（拓宽视野）';
    } else {
      whisper = '差一点点！微调视角让取景环变绿';
    }
  }

  return {
    score,
    passed,
    stars,
    posScore,
    dirScore,
    fovScore,
    dist,
    angleDeg,
    fovErr,
    whisper,
    locked: passed,
  };
}
