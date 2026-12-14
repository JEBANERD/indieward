// Lantern Moth: a tiny open test game for dogfooding IndieWard (card P1-04).
// Fly the moth between lamps. Lit lamps recharge your glow; a bright moth relights cold lamps.
// Light every lamp before your glow runs out.
"use strict";

const W = 1280, H = 720;
const MAX_SPEED = 360;
const GLOW_DECAY = 0.07;
const LAMP_RADIUS = 34;

const canvas = document.getElementById("screen");
const ctx = canvas.getContext("2d");

let text = {};
const t = (key) => text[key] ?? key;

const art = {};
for (const name of ["night", "moth", "lamp"]) {
  const img = new Image();
  img.onload = () => { art[name] = img; };
  img.src = `assets/art/${name}.png`;
}
const music = new Audio("assets/audio/theme.wav");
music.loop = true;
music.volume = 0.5;

const keys = new Set();
let state;

function newGame() {
  const spots = [[220, 520], [420, 300], [640, 560], [860, 280], [1060, 500], [640, 160]];
  state = {
    mode: state ? "play" : "title",
    moth: { x: 160, y: 360, vx: 0, vy: 0, wing: 0 },
    glow: 1.0,
    time: 0,
    chain: 0,
    best: 0,
    lamps: spots.map(([x, y], i) => ({ x, y, lit: i % 2 === 0, charge: 0.6, flicker: 0 })),
  };
}

function litCount() {
  return state.lamps.filter((l) => l.lit).length;
}

function touchLamp(lamp) {
  const m = state.moth;
  if (Math.hypot(lamp.x - m.x, lamp.y - m.y) > LAMP_RADIUS + 18) return;
  if (lamp.lit && lamp.charge > 0.05) {
    state.glow = Math.min(1, state.glow + lamp.charge * 0.02);
    lamp.charge = Math.max(0, lamp.charge - 0.01);
    lamp.flicker = 0.3;
  } else if (!lamp.lit && state.glow > 0.25) {
    lamp.lit = true;
    lamp.charge = state.glow * 0.5;
    state.glow -= 0.25;
    state.chain += 1;
    state.best = Math.max(state.best, state.chain);
  }
}

function update(dt) {
  if (state.mode !== "play") return;
  const m = state.moth;
  const dx = (keys.has("ArrowRight") || keys.has("d")) - (keys.has("ArrowLeft") || keys.has("a"));
  const dy = (keys.has("ArrowDown") || keys.has("s")) - (keys.has("ArrowUp") || keys.has("w"));
  const len = Math.hypot(dx, dy) || 1;
  const speed = MAX_SPEED * (0.5 + state.glow * 0.5);
  m.vx += ((dx / len) * speed - m.vx) * 0.2;
  m.vy += ((dy / len) * speed - m.vy) * 0.2;
  m.x = Math.min(W - 20, Math.max(20, m.x + m.vx * dt));
  m.y = Math.min(H - 20, Math.max(20, m.y + m.vy * dt));
  m.wing += dt * (6 + Math.hypot(m.vx, m.vy) * 0.02);
  state.glow = Math.max(0, state.glow - GLOW_DECAY * dt);
  state.time += dt;
  for (const lamp of state.lamps) {
    if (lamp.lit) lamp.charge = Math.min(1, lamp.charge + dt * 0.05);
    lamp.flicker = Math.max(0, lamp.flicker - dt);
    touchLamp(lamp);
  }
  if (litCount() === state.lamps.length) state.mode = "win";
  else if (state.glow <= 0) state.mode = "lose";
}

function drawLamp(lamp) {
  const a = lamp.flicker > 0 ? 0.6 + 0.4 * Math.abs(Math.sin(lamp.flicker * 40)) : 1;
  if (lamp.lit) {
    const g = ctx.createRadialGradient(lamp.x, lamp.y, 4, lamp.x, lamp.y, 120);
    g.addColorStop(0, `rgba(255, 214, 120, ${0.55 * a})`);
    g.addColorStop(1, "rgba(255, 214, 120, 0)");
    ctx.fillStyle = g;
    ctx.fillRect(lamp.x - 120, lamp.y - 120, 240, 240);
  }
  ctx.globalAlpha = lamp.lit ? a : 0.35;
  if (art.lamp) ctx.drawImage(art.lamp, lamp.x - 32, lamp.y - 32, 64, 64);
  else {
    ctx.fillStyle = "#ffd678";
    ctx.beginPath(); ctx.arc(lamp.x, lamp.y, 20, 0, Math.PI * 2); ctx.fill();
  }
  ctx.globalAlpha = 1;
}

function drawMoth() {
  const m = state.moth;
  const flap = Math.sin(m.wing) * 6 + Math.cos(m.wing * 0.5) * 2;
  const g = ctx.createRadialGradient(m.x, m.y, 2, m.x, m.y, 40 + state.glow * 60);
  g.addColorStop(0, `rgba(255, 240, 200, ${0.6 * state.glow})`);
  g.addColorStop(1, "rgba(255, 240, 200, 0)");
  ctx.fillStyle = g;
  ctx.fillRect(m.x - 100, m.y - 100, 200, 200);
  if (art.moth) ctx.drawImage(art.moth, m.x - 32, m.y - 32 + flap * 0.3, 64, 64);
  else {
    ctx.fillStyle = "#f4ecd8";
    ctx.beginPath(); ctx.ellipse(m.x, m.y, 14, 8 + Math.abs(flap), 0, 0, Math.PI * 2); ctx.fill();
  }
}

function drawText(s, x, y, size, align = "center") {
  ctx.font = `${size}px Georgia, serif`;
  ctx.textAlign = align;
  ctx.fillStyle = "rgba(0, 0, 0, 0.6)";
  ctx.fillText(s, x + 2, y + 2);
  ctx.fillStyle = "#f4ecd8";
  ctx.fillText(s, x, y);
}

function draw() {
  if (art.night) ctx.drawImage(art.night, 0, 0, W, H);
  else { ctx.fillStyle = "#0b0d1a"; ctx.fillRect(0, 0, W, H); }
  ctx.fillStyle = `rgba(5, 6, 15, ${0.55 - 0.08 * litCount()})`;
  ctx.fillRect(0, 0, W, H);
  state.lamps.forEach(drawLamp);
  drawMoth();
  drawText(`${t("hud.glow")}: ${Math.round(state.glow * 100)}%`, 24, 40, 24, "left");
  drawText(`${t("hud.lamps")}: ${litCount()} / ${state.lamps.length}`, 24, 72, 24, "left");
  drawText(`${t("hud.time")}: ${state.time.toFixed(1)}s`, W - 24, 40, 24, "right");
  if (state.mode === "title") {
    drawText(t("game.title"), W / 2, H / 2 - 60, 72);
    drawText(t("game.tagline"), W / 2, H / 2, 26);
    drawText(t("menu.start"), W / 2, H / 2 + 60, 26);
    drawText(t("hint.cold"), W / 2, H - 40, 20);
  } else if (state.mode === "win" || state.mode === "lose") {
    drawText(t(state.mode === "win" ? "end.win" : "end.lose"), W / 2, H / 2, 34);
    if (state.best >= 5) drawText(t("hint.chain"), W / 2, H / 2 + 44, 22);
    drawText(t("menu.restart"), W / 2, H / 2 + 90, 26);
  }
}

let last = performance.now();
function frame(now) {
  update(Math.min(0.05, (now - last) / 1000));
  last = now;
  draw();
  requestAnimationFrame(frame);
}

addEventListener("keydown", (e) => {
  keys.add(e.key.length === 1 ? e.key.toLowerCase() : e.key);
  if (!state) return;
  if (state.mode === "title" && e.key.startsWith("Arrow")) {
    state.mode = "play";
    music.play().catch(() => {});
  }
  if (state.mode !== "play" && state.mode !== "title" && e.key.toLowerCase() === "r") newGame();
  if (e.key.startsWith("Arrow")) e.preventDefault();
});
addEventListener("keyup", (e) => keys.delete(e.key.length === 1 ? e.key.toLowerCase() : e.key));

fetch("locale/en.json")
  .then((r) => r.json())
  .then((table) => { text = table; })
  .catch(() => {})  // opened from disk: the keys show instead of the text
  .finally(() => { newGame(); requestAnimationFrame(frame); });
