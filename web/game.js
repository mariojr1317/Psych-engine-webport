(() => {
  "use strict";

  const WIDTH = 960;
  const HEIGHT = 540;
  const BPM = 124;
  const BEAT = 60 / BPM;
  const STEP = BEAT / 2;
  const INTRO = 1.35;
  const SCROLL_SPEED = 285;
  const RECEPTOR_Y = 430;
  const LANES = 4;
  const LANE_COLORS = ["#60e7ef", "#9b8cff", "#ff70b8", "#ffc66e"];
  const LANE_SYMBOLS = ["←", "↓", "↑", "→"];
  const KEY_TO_LANE = {
    ArrowLeft: 0, ArrowDown: 1, ArrowUp: 2, ArrowRight: 3,
    a: 0, s: 1, w: 2, d: 3,
    A: 0, S: 1, W: 2, D: 3
  };

  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const menuScreen = document.getElementById("menuScreen");
  const pauseScreen = document.getElementById("pauseScreen");
  const resultScreen = document.getElementById("resultScreen");
  const startButton = document.getElementById("startButton");
  const pauseButton = document.getElementById("pauseButton");
  const resumeButton = document.getElementById("resumeButton");
  const retryButton = document.getElementById("retryButton");
  const scoreValue = document.getElementById("scoreValue");
  const comboValue = document.getElementById("comboValue");
  const accuracyValue = document.getElementById("accuracyValue");
  const missValue = document.getElementById("missValue");
  const progressFill = document.getElementById("progressFill");
  const resultTitle = document.getElementById("resultTitle");
  const resultSummary = document.getElementById("resultSummary");

  let state = "menu";
  let notes = [];
  let songStart = 0;
  let pausedAt = 0;
  let elapsed = 0;
  let score = 0;
  let combo = 0;
  let bestCombo = 0;
  let misses = 0;
  let judged = 0;
  let totalTiming = 0;
  let health = 1;
  let lastJudgement = "";
  let judgementUntil = 0;
  let laneFlash = [0, 0, 0, 0];
  let audioContext = null;
  let animationFrame = 0;
  let hitSoundEnabled = true;

  function buildChart() {
    const patterns = [
      [[0], [], [1], [], [2], [], [3], [], [0, 2], [], [1], [], [3], [], [2, 1], []],
      [[3], [], [2], [], [1], [], [0], [], [1, 3], [], [0], [], [2], [], [0, 2], []],
      [[0], [1], [], [2], [3], [], [2], [1], [0, 3], [], [1], [], [2, 3], [], [0], []],
      [[2], [], [0, 1], [], [3], [], [1, 2], [], [0], [], [3, 1], [], [2], [], [0, 3], []],
      [[1], [], [3], [2], [], [0], [1], [], [2, 3], [], [0], [1], [], [3], [0, 2], []]
    ];
    const result = [];
    let id = 0;
    for (let bar = 0; bar < 14; bar += 1) {
      const pattern = patterns[bar % patterns.length];
      for (let step = 0; step < pattern.length; step += 1) {
        const lanes = pattern[step];
        if (!lanes || lanes.length === 0) continue;
        const time = INTRO + (bar * 16 + step) * STEP;
        for (const lane of lanes) {
          result.push({ id: id++, lane, time, hit: false, missed: false });
        }
      }
    }
    return result;
  }

  function resetGame() {
    notes = buildChart();
    score = 0;
    combo = 0;
    bestCombo = 0;
    misses = 0;
    judged = 0;
    totalTiming = 0;
    health = 1;
    elapsed = 0;
    lastJudgement = "";
    judgementUntil = 0;
    laneFlash = [0, 0, 0, 0];
    updateHud();
  }

  function updateHud() {
    scoreValue.textContent = String(score).padStart(6, "0");
    comboValue.textContent = String(combo);
    missValue.textContent = String(misses);
    const accuracy = judged > 0 ? Math.max(0, 100 - (totalTiming / judged) * 100).toFixed(1) : "100.0";
    accuracyValue.textContent = accuracy + "%";
    progressFill.style.width = Math.min(100, elapsed / (INTRO + 14 * 16 * STEP) * 100) + "%";
  }

  function startGame() {
    resetGame();
    menuScreen.classList.add("hidden");
    resultScreen.classList.add("hidden");
    pauseScreen.classList.add("hidden");
    pauseButton.disabled = false;
    pauseButton.textContent = "Ⅱ";
    state = "playing";
    songStart = performance.now() / 1000;
    elapsed = 0;
    startMusic();
    if (!animationFrame) loop();
  }

  function pauseGame() {
    if (state === "playing") {
      state = "paused";
      pausedAt = performance.now() / 1000;
      pauseScreen.classList.remove("hidden");
      pauseButton.textContent = "▶";
      if (audioContext && audioContext.state === "running") audioContext.suspend();
    } else if (state === "paused") {
      const now = performance.now() / 1000;
      songStart += now - pausedAt;
      state = "playing";
      pauseScreen.classList.add("hidden");
      pauseButton.textContent = "Ⅱ";
      if (audioContext && audioContext.state === "suspended") audioContext.resume();
    }
  }

  function finishGame() {
    state = "ended";
    pauseButton.disabled = true;
    if (audioContext && audioContext.state === "running") audioContext.suspend();
    const accuracy = judged > 0 ? Math.max(0, 100 - (totalTiming / judged) * 100).toFixed(1) : "100.0";
    resultTitle.textContent = misses === 0 ? "PERFECT RUN" : (Number(accuracy) >= 85 ? "NICE!" : "TRY AGAIN");
    resultSummary.textContent = "Score: " + score.toLocaleString("es-SV") + " · Accuracy: " + accuracy + "% · Misses: " + misses;
    resultScreen.classList.remove("hidden");
  }

  function judgeLane(lane) {
    if (state !== "playing") return;
    laneFlash[lane] = 0.14;
    let closest = null;
    let closestDiff = Infinity;
    for (const note of notes) {
      if (note.lane !== lane || note.hit || note.missed) continue;
      const diff = note.time - elapsed;
      const abs = Math.abs(diff);
      if (abs < closestDiff) {
        closest = note;
        closestDiff = abs;
      }
    }
    if (!closest || closestDiff > 0.22) return;

    closest.hit = true;
    const diff = Math.abs(closest.time - elapsed);
    judged += 1;
    totalTiming += diff / 0.22;
    combo += 1;
    bestCombo = Math.max(bestCombo, combo);
    let points = 50;
    if (diff <= 0.055) {
      points = 350;
      showJudgement("PERFECT", "#60e7ef");
    } else if (diff <= 0.115) {
      points = 250;
      showJudgement("GREAT", "#a99aff");
    } else if (diff <= 0.17) {
      points = 150;
      showJudgement("GOOD", "#ff8fc9");
    } else {
      points = 50;
      showJudgement("BAD", "#ffc66e");
      health = Math.max(0, health - 0.035);
    }
    score += points;
    updateHud();
    playHitSound(lane, points);
  }

  function showJudgement(label, color) {
    lastJudgement = label;
    judgementUntil = elapsed + 0.48;
    judgementColor = color;
  }
  let judgementColor = "#ffffff";

  function missNote(note) {
    note.missed = true;
    misses += 1;
    judged += 1;
    totalTiming += 1;
    combo = 0;
    health = Math.max(0, health - 0.055);
    showJudgement("MISS", "#ff6e8f");
    updateHud();
  }

  function ensureAudio() {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return null;
    if (!audioContext) audioContext = new AudioCtx();
    if (audioContext.state === "suspended") audioContext.resume();
    return audioContext;
  }

  function tone(ctxAudio, frequency, at, duration, volume, type) {
    const oscillator = ctxAudio.createOscillator();
    const gain = ctxAudio.createGain();
    oscillator.type = type || "sine";
    oscillator.frequency.setValueAtTime(frequency, at);
    gain.gain.setValueAtTime(0.0001, at);
    gain.gain.exponentialRampToValueAtTime(Math.max(0.0002, volume), at + 0.008);
    gain.gain.exponentialRampToValueAtTime(0.0001, at + duration);
    oscillator.connect(gain);
    gain.connect(ctxAudio.destination);
    oscillator.start(at);
    oscillator.stop(at + duration + 0.02);
  }

  function kick(ctxAudio, at) {
    const oscillator = ctxAudio.createOscillator();
    const gain = ctxAudio.createGain();
    oscillator.type = "sine";
    oscillator.frequency.setValueAtTime(130, at);
    oscillator.frequency.exponentialRampToValueAtTime(42, at + 0.14);
    gain.gain.setValueAtTime(0.0001, at);
    gain.gain.exponentialRampToValueAtTime(0.27, at + 0.006);
    gain.gain.exponentialRampToValueAtTime(0.0001, at + 0.19);
    oscillator.connect(gain);
    gain.connect(ctxAudio.destination);
    oscillator.start(at);
    oscillator.stop(at + 0.21);
  }

  function noiseHat(ctxAudio, at) {
    const bufferSize = Math.floor(ctxAudio.sampleRate * 0.045);
    const buffer = ctxAudio.createBuffer(1, bufferSize, ctxAudio.sampleRate);
    const channel = buffer.getChannelData(0);
    for (let i = 0; i < bufferSize; i += 1) channel[i] = (Math.random() * 2 - 1) * (1 - i / bufferSize);
    const source = ctxAudio.createBufferSource();
    const filter = ctxAudio.createBiquadFilter();
    const gain = ctxAudio.createGain();
    source.buffer = buffer;
    filter.type = "highpass";
    filter.frequency.value = 6500;
    gain.gain.setValueAtTime(0.045, at);
    gain.gain.exponentialRampToValueAtTime(0.0001, at + 0.045);
    source.connect(filter);
    filter.connect(gain);
    gain.connect(ctxAudio.destination);
    source.start(at);
  }

  function startMusic() {
    const ctxAudio = ensureAudio();
    if (!ctxAudio) return;
    const base = ctxAudio.currentTime + 0.12;
    const totalBeats = Math.ceil((INTRO + 14 * 16 * STEP + 1) / BEAT);
    const bassNotes = [55, 65.4, 73.4, 65.4, 49, 58.3, 65.4, 58.3];
    for (let beat = 0; beat < totalBeats; beat += 1) {
      const at = base + beat * BEAT;
      if (beat % 4 === 0) kick(ctxAudio, at);
      if (beat % 4 === 2) {
        tone(ctxAudio, 185, at, 0.12, 0.085, "triangle");
        tone(ctxAudio, 92, at, 0.11, 0.07, "sine");
      }
      noiseHat(ctxAudio, at + 0.01);
      if (beat % 2 === 0) {
        const bass = bassNotes[Math.floor(beat / 2) % bassNotes.length];
        tone(ctxAudio, bass, at + 0.025, 0.28, 0.055, "sawtooth");
      }
    }
  }

  function playHitSound(lane, points) {
    if (!hitSoundEnabled || !audioContext || audioContext.state !== "running") return;
    const frequencies = [440, 523.25, 659.25, 783.99];
    const volume = points >= 250 ? 0.06 : 0.035;
    tone(audioContext, frequencies[lane], audioContext.currentTime, 0.09, volume, "sine");
  }

  function roundedRect(context, x, y, width, height, radius) {
    const r = Math.min(radius, width / 2, height / 2);
    context.beginPath();
    context.moveTo(x + r, y);
    context.arcTo(x + width, y, x + width, y + height, r);
    context.arcTo(x + width, y + height, x, y + height, r);
    context.arcTo(x, y + height, x, y, r);
    context.arcTo(x, y, x + width, y, r);
    context.closePath();
  }

  function drawBackground(time) {
    const gradient = ctx.createLinearGradient(0, 0, 0, HEIGHT);
    gradient.addColorStop(0, "#11162e");
    gradient.addColorStop(0.54, "#0d1226");
    gradient.addColorStop(1, "#090c19");
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);

    const glow = ctx.createRadialGradient(480, 150, 15, 480, 150, 450);
    glow.addColorStop(0, "rgba(91, 116, 220, .18)");
    glow.addColorStop(1, "rgba(91, 116, 220, 0)");
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);

    ctx.strokeStyle = "rgba(148, 166, 255, .055)";
    ctx.lineWidth = 1;
    for (let y = 35; y < HEIGHT; y += 35) {
      const offset = (time * 20) % 35;
      ctx.beginPath();
      ctx.moveTo(0, y + offset);
      ctx.lineTo(WIDTH, y + offset);
      ctx.stroke();
    }
    for (let i = 0; i < 36; i += 1) {
      const x = (i * 179 + 33) % WIDTH;
      const y = (i * 97 + 18) % HEIGHT;
      ctx.fillStyle = "rgba(190, 205, 255, " + (0.15 + ((i % 4) * 0.07)) + ")";
      ctx.fillRect(x, y, 2, 2);
    }
  }

  function drawHighway(time) {
    const laneWidth = 100;
    const highwayWidth = laneWidth * LANES;
    const left = (WIDTH - highwayWidth) / 2;
    ctx.save();

    ctx.fillStyle = "rgba(5, 8, 19, .76)";
    ctx.fillRect(left - 26, 0, highwayWidth + 52, HEIGHT);
    ctx.strokeStyle = "rgba(148, 169, 255, .16)";
    ctx.lineWidth = 2;
    ctx.strokeRect(left - 26, 0, highwayWidth + 52, HEIGHT);

    for (let lane = 0; lane < LANES; lane += 1) {
      const x = left + lane * laneWidth;
      ctx.fillStyle = lane % 2 === 0 ? "rgba(116, 130, 205, .045)" : "rgba(116, 130, 205, .075)";
      ctx.fillRect(x, 0, laneWidth, HEIGHT);
      if (lane > 0) {
        ctx.strokeStyle = "rgba(159, 171, 255, .12)";
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, HEIGHT);
        ctx.stroke();
      }

      const active = laneFlash[lane] > 0;
      ctx.save();
      ctx.shadowBlur = active ? 24 : 0;
      ctx.shadowColor = LANE_COLORS[lane];
      ctx.fillStyle = active ? LANE_COLORS[lane] : "rgba(23, 30, 58, .95)";
      ctx.strokeStyle = LANE_COLORS[lane];
      ctx.lineWidth = active ? 3 : 1.4;
      roundedRect(ctx, x + 13, RECEPTOR_Y - 18, laneWidth - 26, 37, 9);
      ctx.fill();
      ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.fillStyle = active ? "#08101c" : LANE_COLORS[lane];
      ctx.font = "bold 25px system-ui";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(LANE_SYMBOLS[lane], x + laneWidth / 2, RECEPTOR_Y + 1);
      ctx.restore();
    }

    ctx.strokeStyle = "rgba(255,255,255,.16)";
    ctx.setLineDash([5, 8]);
    ctx.beginPath();
    ctx.moveTo(left - 12, RECEPTOR_Y + 39);
    ctx.lineTo(left + highwayWidth + 12, RECEPTOR_Y + 39);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = "rgba(190, 201, 255, .4)";
    ctx.font = "700 10px system-ui";
    ctx.textAlign = "left";
    ctx.fillText("NEON CIRCUIT", left - 10, 25);
    ctx.textAlign = "right";
    ctx.fillText("124 BPM", left + highwayWidth + 10, 25);

    ctx.restore();
  }

  function drawNotes() {
    const laneWidth = 100;
    const left = (WIDTH - laneWidth * LANES) / 2;
    for (const note of notes) {
      if (note.hit || note.missed) continue;
      const y = RECEPTOR_Y - (note.time - elapsed) * SCROLL_SPEED;
      if (y < -35 || y > HEIGHT + 30) continue;
      const x = left + note.lane * laneWidth + 13;
      const color = LANE_COLORS[note.lane];
      ctx.save();
      ctx.shadowColor = color;
      ctx.shadowBlur = 19;
      ctx.fillStyle = color;
      roundedRect(ctx, x, y - 15, laneWidth - 26, 30, 8);
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.fillStyle = "#101426";
      ctx.font = "bold 22px system-ui";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(LANE_SYMBOLS[note.lane], x + (laneWidth - 26) / 2, y + 1);
      ctx.restore();
    }
  }

  function drawHealth() {
    const x = 30;
    const y = HEIGHT - 24;
    const width = 170;
    roundedRect(ctx, x, y, width, 6, 3);
    ctx.fillStyle = "rgba(255,255,255,.1)";
    ctx.fill();
    roundedRect(ctx, x, y, width * health, 6, 3);
    ctx.fillStyle = health > 0.4 ? "#60e7c1" : "#ff6e8f";
    ctx.fill();
    ctx.fillStyle = "rgba(196,205,255,.56)";
    ctx.font = "700 9px system-ui";
    ctx.textAlign = "left";
    ctx.fillText("SYNC", x, y - 8);
  }

  function drawJudgement() {
    if (!lastJudgement || elapsed > judgementUntil) return;
    const alpha = Math.min(1, (judgementUntil - elapsed) / 0.14);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.fillStyle = judgementColor;
    ctx.shadowColor = judgementColor;
    ctx.shadowBlur = 18;
    ctx.font = "900 27px system-ui";
    ctx.textAlign = "center";
    ctx.fillText(lastJudgement, WIDTH / 2, 340);
    ctx.restore();
  }

  function drawFrame() {
    drawBackground(elapsed);
    drawHighway(elapsed);
    drawNotes();
    drawHealth();
    drawJudgement();
  }

  function loop() {
    animationFrame = requestAnimationFrame(loop);
    const now = performance.now() / 1000;
    if (state === "playing") {
      elapsed = now - songStart;
      for (const note of notes) {
        if (!note.hit && !note.missed && elapsed > note.time + 0.22) missNote(note);
      }
      for (let lane = 0; lane < LANES; lane += 1) laneFlash[lane] = Math.max(0, laneFlash[lane] - 1 / 60);
      updateHud();
      if (elapsed >= INTRO + 14 * 16 * STEP + 1.4 || health <= 0) finishGame();
    }
    drawFrame();
    if (state === "ended") {
      cancelAnimationFrame(animationFrame);
      animationFrame = 0;
    }
  }

  startButton.addEventListener("click", startGame);
  retryButton.addEventListener("click", startGame);
  pauseButton.addEventListener("click", pauseGame);
  resumeButton.addEventListener("click", pauseGame);

  document.addEventListener("keydown", (event) => {
    const lane = KEY_TO_LANE[event.key];
    if (lane !== undefined) {
      if (state === "playing") event.preventDefault();
      if (!event.repeat) judgeLane(lane);
    } else if (event.key === "Escape" && (state === "playing" || state === "paused")) {
      pauseGame();
    }
  });

  document.querySelectorAll("[data-lane]").forEach((button) => {
    const lane = Number(button.getAttribute("data-lane"));
    button.addEventListener("pointerdown", (event) => {
      event.preventDefault();
      judgeLane(lane);
    });
  });

  canvas.addEventListener("pointerdown", (event) => {
    if (state !== "playing") return;
    const rect = canvas.getBoundingClientRect();
    const x = (event.clientX - rect.left) / rect.width * WIDTH;
    const laneWidth = 100;
    const left = (WIDTH - laneWidth * LANES) / 2;
    const lane = Math.floor((x - left) / laneWidth);
    if (lane >= 0 && lane < LANES) judgeLane(lane);
  });

  document.addEventListener("visibilitychange", () => {
    if (document.hidden && state === "playing") pauseGame();
  });

  resetGame();
  drawFrame();
})();