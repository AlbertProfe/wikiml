// Main UI & Canvas renderer for MNIST Neural Net Playground
const worker = new Worker("worker.js");

const LR_STEPS = [0.005, 0.01, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 0.8, 1.0, 1.5];
const BS_STEPS = [4, 8, 16, 32, 64];

const state = {
  ready: false,
  activeTab: "train",
  displayMode: "weights", // weights | signals
  showNumbers: false,
  selectedNeuron: null, // index in Hidden Layer 1, or null
  snapshot: null,
  h1Hitboxes: [],
  // Backprop
  bpData: null,
  bpStep: 0,
  bpSteps: [],
  bpTimer: null,
  // Test
  testGridItems: [],
  selectedTestIdx: null,
  drawHasInk: false,
  predReqId: 0,
  // Current hyperparams mirrored for steppers
  lrIndex: LR_STEPS.indexOf(0.3),
  bsIndex: BS_STEPS.indexOf(16),
};

// DOM references
const $ = (id) => document.getElementById(id);
const els = {
  statusBadge: $("status-badge"),
  themeToggle: $("theme-toggle"),
  themeLabel: $("theme-label"),
  ctrlLayers: $("ctrl-layers"),
  ctrlNeurons: $("ctrl-neurons"),
  ctrlActivation: $("ctrl-activation"),
  lrDec: $("lr-dec"),
  lrInc: $("lr-inc"),
  lrVal: $("lr-val"),
  bsDec: $("bs-dec"),
  bsInc: $("bs-inc"),
  bsVal: $("bs-val"),
  btnReset: $("btn-reset"),
  archShape: $("arch-shape"),
  archParams: $("arch-params"),
  btnPlay: $("btn-play"),
  btnStep: $("btn-step"),
  btnEpoch: $("btn-epoch"),
  ctrlSpeed: $("ctrl-speed"),
  modeWeights: $("mode-weights"),
  modeSignals: $("mode-signals"),
  chkNumbers: $("chk-numbers"),
  mEpoch: $("m-epoch"),
  mExamples: $("m-examples"),
  mTestAcc: $("m-test-acc"),
  mTestLoss: $("m-test-loss"),
  mTrainLoss: $("m-train-loss"),
  netCanvas: $("network-canvas"),
  inspector: $("neuron-inspector"),
  inspTitle: $("insp-title"),
  inspPrev: $("insp-prev"),
  inspNext: $("insp-next"),
  inspClose: $("insp-close"),
  inspInput: $("insp-input"),
  inspWeights: $("insp-weights"),
  inspProduct: $("insp-product"),
  inspDot: $("insp-dot"),
  inspBias: $("insp-bias"),
  inspZ: $("insp-z"),
  inspA: $("insp-a"),
  inspCurveLabel: $("insp-curve-label"),
  inspCurve: $("insp-curve"),
  lossChart: $("loss-chart"),
  accChart: $("acc-chart"),
  // Backprop
  bpPrev: $("bp-prev"),
  bpPlay: $("bp-play"),
  bpNext: $("bp-next"),
  bpNew: $("bp-new"),
  bpStepsBar: $("bp-steps-bar"),
  bpCanvas: $("bp-canvas"),
  bpExampleMeta: $("bp-example-meta"),
  bpStepBadge: $("bp-step-badge"),
  bpStepTitle: $("bp-step-title"),
  bpStepDesc: $("bp-step-desc"),
  bpStepFormula: $("bp-step-formula"),
  bpStepNumbers: $("bp-step-numbers"),
  // Test
  drawCanvas: $("draw-canvas"),
  drawPreview: $("draw-preview"),
  btnClearDraw: $("btn-clear-draw"),
  testSourceLabel: $("test-source-label"),
  predDigit: $("pred-digit"),
  predConf: $("pred-conf"),
  predBars: $("pred-bars"),
  testGrid: $("test-grid"),
  testGridSummary: $("test-grid-summary"),
  btnShuffleTest: $("btn-shuffle-test"),
};

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function isDark() {
  return document.documentElement.getAttribute("data-theme") === "dark";
}

function updateThemeButton() {
  els.themeLabel.textContent = isDark() ? "Light" : "Dark";
}

els.themeToggle.addEventListener("click", () => {
  const next = isDark() ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", next);
  try {
    localStorage.setItem("wikiml-mnist-theme", next);
  } catch (e) {}
  updateThemeButton();
  redrawAll();
});
updateThemeButton();

// Helpers for hi-DPI canvas sizing
function prepCanvas(canvas) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const rect = canvas.getBoundingClientRect();
  const w = Math.max(100, Math.round(rect.width));
  const h = Math.max(100, Math.round(rect.height));
  if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
  }
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx, w, h };
}

function divergingColor(val, maxAbs) {
  const t = Math.max(-1, Math.min(1, val / (maxAbs || 1e-5)));
  const dark = isDark();
  if (t >= 0) {
    // Blue / Pine-Foam
    const r = dark ? Math.round(38 + (86 - 38) * t) : Math.round(244 + (37 - 244) * t);
    const g = dark ? Math.round(36 + (168 - 36) * t) : Math.round(246 + (99 - 246) * t);
    const b = dark ? Math.round(58 + (214 - 58) * t) : Math.round(250 + (235 - 250) * t);
    return [r, g, b];
  } else {
    const u = -t;
    // Coral / Rose Pine Love
    const r = dark ? Math.round(38 + (235 - 38) * u) : Math.round(244 + (225 - 244) * u);
    const g = dark ? Math.round(36 + (111 - 36) * u) : Math.round(246 + (29 - 246) * u);
    const b = dark ? Math.round(58 + (146 - 58) * u) : Math.round(250 + (72 - 250) * u);
    return [r, g, b];
  }
}

function drawDigitToCanvas(ctx, pixels, x, y, size) {
  const off = document.createElement("canvas");
  off.width = 28;
  off.height = 28;
  const octx = off.getContext("2d");
  const img = octx.createImageData(28, 28);
  const dark = isDark();
  for (let i = 0; i < 784; i++) {
    const v = Math.max(0, Math.min(1, pixels[i]));
    let r, g, b;
    if (dark) {
      r = Math.round(24 + v * 212);
      g = Math.round(22 + v * 208);
      b = Math.round(38 + v * 208);
    } else {
      const c = Math.round(250 - v * 232);
      r = c; g = c; b = Math.round(252 - v * 222);
    }
    img.data[i * 4] = r;
    img.data[i * 4 + 1] = g;
    img.data[i * 4 + 2] = b;
    img.data[i * 4 + 3] = 255;
  }
  octx.putImageData(img, 0, 0);
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(off, x, y, size, size);
}

function drawDivergingTileToCanvas(ctx, values, maxAbs, x, y, size) {
  const off = document.createElement("canvas");
  off.width = 28;
  off.height = 28;
  const octx = off.getContext("2d");
  const img = octx.createImageData(28, 28);
  for (let i = 0; i < 784; i++) {
    const [r, g, b] = divergingColor(values[i], maxAbs);
    img.data[i * 4] = r;
    img.data[i * 4 + 1] = g;
    img.data[i * 4 + 2] = b;
    img.data[i * 4 + 3] = 255;
  }
  octx.putImageData(img, 0, 0);
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(off, x, y, size, size);
}

function countParams(sizes) {
  let total = 0;
  for (let l = 0; l < sizes.length - 1; l++) {
    total += sizes[l] * sizes[l + 1] + sizes[l + 1];
  }
  return total;
}

function updateArchSummary() {
  const hLayers = parseInt(els.ctrlLayers.value, 10);
  const hSize = parseInt(els.ctrlNeurons.value, 10);
  const sizes = [784];
  for (let i = 0; i < hLayers; i++) sizes.push(hSize);
  sizes.push(10);
  els.archShape.textContent = sizes.join(" → ");
  els.archParams.textContent = countParams(sizes).toLocaleString() + " params";
}

function getCurrentCfg() {
  return {
    hiddenLayers: parseInt(els.ctrlLayers.value, 10),
    hiddenSize: parseInt(els.ctrlNeurons.value, 10),
    activation: els.ctrlActivation.value,
    lr: LR_STEPS[state.lrIndex],
    batchSize: BS_STEPS[state.bsIndex],
  };
}

function resetNetwork() {
  updateArchSummary();
  state.selectedNeuron = null;
  els.inspector.classList.add("hidden");
  stopBpAuto();
  worker.postMessage({ type: "reset", cfg: getCurrentCfg() });
  if (state.activeTab === "backprop") {
    worker.postMessage({ type: "getBackprop" });
  } else if (state.activeTab === "test") {
    requestTestGrid(false);
  }
}

// Architecture & hyperparam events
els.ctrlLayers.addEventListener("change", resetNetwork);
els.ctrlNeurons.addEventListener("change", resetNetwork);
els.ctrlActivation.addEventListener("change", () => {
  // Set a friendly default learning rate per activation
  const a = els.ctrlActivation.value;
  if (a === "relu") state.lrIndex = LR_STEPS.indexOf(0.05);
  else if (a === "tanh") state.lrIndex = LR_STEPS.indexOf(0.15);
  else state.lrIndex = LR_STEPS.indexOf(0.3);
  els.lrVal.textContent = LR_STEPS[state.lrIndex].toFixed(LR_STEPS[state.lrIndex] < 0.01 ? 3 : 2);
  resetNetwork();
});

els.lrDec.addEventListener("click", () => {
  if (state.lrIndex > 0) state.lrIndex--;
  const lr = LR_STEPS[state.lrIndex];
  els.lrVal.textContent = lr.toFixed(lr < 0.01 ? 3 : 2);
  worker.postMessage({ type: "setHyperparams", lr });
});
els.lrInc.addEventListener("click", () => {
  if (state.lrIndex < LR_STEPS.length - 1) state.lrIndex++;
  const lr = LR_STEPS[state.lrIndex];
  els.lrVal.textContent = lr.toFixed(lr < 0.01 ? 3 : 2);
  worker.postMessage({ type: "setHyperparams", lr });
});

els.bsDec.addEventListener("click", () => {
  if (state.bsIndex > 0) state.bsIndex--;
  const bs = BS_STEPS[state.bsIndex];
  els.bsVal.textContent = String(bs);
  worker.postMessage({ type: "setHyperparams", batchSize: bs });
});
els.bsInc.addEventListener("click", () => {
  if (state.bsIndex < BS_STEPS.length - 1) state.bsIndex++;
  const bs = BS_STEPS[state.bsIndex];
  els.bsVal.textContent = String(bs);
  worker.postMessage({ type: "setHyperparams", batchSize: bs });
});

els.btnReset.addEventListener("click", resetNetwork);

// Tabs
document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    const tab = btn.dataset.tab;
    state.activeTab = tab;
    document.querySelectorAll(".tab").forEach((b) => {
      const active = b.dataset.tab === tab;
      b.classList.toggle("active", active);
      b.setAttribute("aria-selected", active ? "true" : "false");
    });
    document.querySelectorAll(".tab-panel").forEach((p) => {
      p.classList.toggle("active", p.id === "panel-" + tab);
    });

    if (tab !== "backprop") stopBpAuto();
    if (tab === "backprop") {
      worker.postMessage({ type: "getBackprop", exampleIdx: state.bpData ? state.bpData.exampleIdx : undefined });
    } else if (tab === "test") {
      requestTestGrid(false);
      if (state.drawHasInk) runDrawPrediction();
    } else {
      redrawAll();
    }
  });
});

// Train tab controls
els.btnPlay.addEventListener("click", () => {
  if (!state.snapshot) return;
  if (state.snapshot.isPlaying) {
    worker.postMessage({ type: "pause" });
  } else {
    worker.postMessage({ type: "setSpeed", speed: els.ctrlSpeed.value });
    worker.postMessage({ type: "play" });
  }
});

els.btnStep.addEventListener("click", () => {
  worker.postMessage({ type: "step" });
});

els.btnEpoch.addEventListener("click", () => {
  worker.postMessage({ type: "trainEpoch", fast: true });
});

els.ctrlSpeed.addEventListener("change", () => {
  worker.postMessage({ type: "setSpeed", speed: els.ctrlSpeed.value });
});

els.modeWeights.addEventListener("click", () => {
  state.displayMode = "weights";
  els.modeWeights.classList.add("active");
  els.modeSignals.classList.remove("active");
  drawNetworkDiagram();
});
els.modeSignals.addEventListener("click", () => {
  state.displayMode = "signals";
  els.modeSignals.classList.add("active");
  els.modeWeights.classList.remove("active");
  drawNetworkDiagram();
});
els.chkNumbers.addEventListener("change", () => {
  state.showNumbers = els.chkNumbers.checked;
  drawNetworkDiagram();
});

// Inspector controls
els.inspClose.addEventListener("click", () => {
  state.selectedNeuron = null;
  els.inspector.classList.add("hidden");
  drawNetworkDiagram();
});
els.inspPrev.addEventListener("click", () => {
  if (!state.snapshot || state.selectedNeuron === null) return;
  const n = state.snapshot.layerSizes[1];
  state.selectedNeuron = (state.selectedNeuron - 1 + n) % n;
  renderInspector();
  drawNetworkDiagram();
});
els.inspNext.addEventListener("click", () => {
  if (!state.snapshot || state.selectedNeuron === null) return;
  const n = state.snapshot.layerSizes[1];
  state.selectedNeuron = (state.selectedNeuron + 1) % n;
  renderInspector();
  drawNetworkDiagram();
});

// Network diagram click & hover for Layer 1 neurons
els.netCanvas.addEventListener("click", (ev) => {
  const rect = els.netCanvas.getBoundingClientRect();
  const mx = ev.clientX - rect.left;
  const my = ev.clientY - rect.top;
  for (const hb of state.h1Hitboxes) {
    if (mx >= hb.x && mx <= hb.x + hb.w && my >= hb.y && my <= hb.y + hb.h) {
      state.selectedNeuron = hb.idx;
      els.inspector.classList.remove("hidden");
      renderInspector();
      drawNetworkDiagram();
      return;
    }
  }
});

els.netCanvas.addEventListener("mousemove", (ev) => {
  const rect = els.netCanvas.getBoundingClientRect();
  const mx = ev.clientX - rect.left;
  const my = ev.clientY - rect.top;
  let hit = false;
  for (const hb of state.h1Hitboxes) {
    if (mx >= hb.x && mx <= hb.x + hb.w && my >= hb.y && my <= hb.y + hb.h) {
      hit = true;
      break;
    }
  }
  els.netCanvas.style.cursor = hit ? "pointer" : "default";
});

// ============================================================
// RENDERING: NETWORK DIAGRAM
// ============================================================
function drawNetworkDiagram() {
  const snap = state.snapshot;
  if (!snap) return;
  const { ctx, w, h } = prepCanvas(els.netCanvas);
  ctx.clearRect(0, 0, w, h);

  const textColor = cssVar("--text");
  const mutedColor = cssVar("--text-muted");
  const borderColor = cssVar("--border-strong");
  const primaryColor = cssVar("--primary");
  const okColor = cssVar("--ok");
  const posColor = cssVar("--pos");
  const negColor = cssVar("--neg");

  const sizes = snap.layerSizes; // [784, H1, ..., 10]
  const nHidden = sizes.length - 2;
  const topPad = 34;
  const botPad = 18;
  const usableH = h - topPad - botPad;

  // Column X positions
  const inputX = 36;
  const inputSize = 112;
  const outX = w - 165;
  const h1StartX = inputX + inputSize + 68;
  const hiddenSpan = Math.max(160, outX - h1StartX);

  const colXs = [];
  for (let i = 0; i < nHidden; i++) {
    colXs.push(h1StartX + (hiddenSpan * i) / nHidden);
  }

  // Layer headers
  ctx.font = "600 12px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
  ctx.fillStyle = mutedColor;
  ctx.textAlign = "center";
  ctx.fillText("Input (28×28)", inputX + inputSize / 2, 18);
  for (let i = 0; i < nHidden; i++) {
    ctx.fillText(`Hidden ${i + 1} (${sizes[i + 1]})`, colXs[i], 18);
  }
  ctx.fillText("Output (0–9)", outX + 46, 18);

  // Compute node positions for hidden layers & output
  const nodePos = []; // [layerIdx 1..L] -> [{x, y, r}]
  state.h1Hitboxes = [];

  for (let l = 1; l <= nHidden; l++) {
    const count = sizes[l];
    const arr = [];
    const cx = colXs[l - 1];
    if (l === 1 && count > 16) {
      // Two neat columns for 32 neurons so tiles never overlap
      const half = Math.ceil(count / 2);
      const stepY = usableH / half;
      const tileSize = Math.min(20, Math.floor(stepY - 4));
      for (let j = 0; j < count; j++) {
        const col = j < half ? 0 : 1;
        const row = j < half ? j : j - half;
        const ny = topPad + stepY * (row + 0.5);
        const nx = cx + (col === 0 ? -24 : 24);
        arr.push({ x: nx, y: ny, r: 7, tileSize });
      }
    } else {
      const stepY = usableH / count;
      const tileSize = l === 1 ? Math.min(24, Math.max(14, Math.floor(stepY - 4))) : 0;
      const r = Math.min(11, Math.max(5.5, stepY * 0.34));
      for (let j = 0; j < count; j++) {
        arr.push({ x: cx, y: topPad + stepY * (j + 0.5), r, tileSize });
      }
    }
    nodePos[l] = arr;
  }

  // Output layer positions
  const outPos = [];
  const outStepY = usableH / 10;
  for (let j = 0; j < 10; j++) {
    outPos.push({ x: outX, y: topPad + outStepY * (j + 0.5), r: 10 });
  }
  nodePos[nHidden + 1] = outPos;

  // Input digit box
  const inputY = topPad + (usableH - inputSize) / 2 - 12;
  drawDigitToCanvas(ctx, snap.examplePixels, inputX, inputY, inputSize);
  ctx.strokeStyle = borderColor;
  ctx.lineWidth = 1.5;
  ctx.strokeRect(inputX - 0.5, inputY - 0.5, inputSize + 1, inputSize + 1);

  ctx.fillStyle = textColor;
  ctx.font = "700 13px ui-monospace, SFMono-Regular, monospace";
  ctx.textAlign = "center";
  ctx.fillText(`Label: ${snap.exampleLabel}`, inputX + inputSize / 2, inputY + inputSize + 20);

  // Subtle fan lines from input image to Hidden 1
  ctx.save();
  ctx.lineWidth = 1;
  for (let j = 0; j < nodePos[1].length; j++) {
    const target = nodePos[1][j];
    const actVal = snap.as[1][j];
    ctx.strokeStyle = isDark()
      ? `rgba(156, 207, 216, ${0.08 + Math.min(0.35, Math.abs(actVal) * 0.3)})`
      : `rgba(39, 128, 227, ${0.08 + Math.min(0.32, Math.abs(actVal) * 0.28)})`;
    ctx.beginPath();
    ctx.moveTo(inputX + inputSize + 2, inputY + inputSize / 2);
    ctx.lineTo(target.x - (target.tileSize || 16) - 6, target.y);
    ctx.stroke();
  }
  ctx.restore();

  // Inter-layer connections (Hidden 1 -> ... -> Output)
  for (let l = 1; l <= nHidden; l++) {
    const fromNodes = nodePos[l];
    const toNodes = nodePos[l + 1];
    const wArr = snap.W[l]; // [fromCount * toCount]
    const prevA = snap.as[l];
    const fanOut = toNodes.length;

    let maxMag = 0.01;
    for (let i = 0; i < fromNodes.length; i++) {
      for (let j = 0; j < fanOut; j++) {
        const raw = state.displayMode === "signals" ? prevA[i] * wArr[i * fanOut + j] : wArr[i * fanOut + j];
        const ab = Math.abs(raw);
        if (ab > maxMag) maxMag = ab;
      }
    }

    for (let i = 0; i < fromNodes.length; i++) {
      const fn = fromNodes[i];
      for (let j = 0; j < fanOut; j++) {
        const tn = toNodes[j];
        const val = state.displayMode === "signals" ? prevA[i] * wArr[i * fanOut + j] : wArr[i * fanOut + j];
        const norm = Math.abs(val) / maxMag;
        if (norm < 0.06) continue;
        ctx.strokeStyle = val >= 0 ? posColor : negColor;
        ctx.globalAlpha = 0.08 + norm * 0.65;
        ctx.lineWidth = 0.5 + norm * 2.0;
        ctx.beginPath();
        ctx.moveTo(fn.x + fn.r, fn.y);
        ctx.lineTo(tn.x - tn.r, tn.y);
        ctx.stroke();
      }
    }
    ctx.globalAlpha = 1;
  }

  // Draw Hidden Layer 1: 28x28 weight tiles + activation circles
  const W0 = snap.W[0]; // [784 * H1]
  const H1 = sizes[1];
  let maxW0 = 0.05;
  for (let k = 0; k < W0.length; k++) {
    const ab = Math.abs(W0[k]);
    if (ab > maxW0) maxW0 = ab;
  }
  const tileBuf = new Float32Array(784);

  for (let j = 0; j < H1; j++) {
    const nd = nodePos[1][j];
    const ts = nd.tileSize;
    for (let p = 0; p < 784; p++) tileBuf[p] = W0[p * H1 + j];

    const tx = Math.round(nd.x - ts - nd.r - 5);
    const ty = Math.round(nd.y - ts / 2);
    drawDivergingTileToCanvas(ctx, tileBuf, maxW0, tx, ty, ts);

    const isSelected = state.selectedNeuron === j;
    ctx.strokeStyle = isSelected ? primaryColor : borderColor;
    ctx.lineWidth = isSelected ? 2.2 : 1;
    ctx.strokeRect(tx - 0.5, ty - 0.5, ts + 1, ts + 1);

    // Activation circle
    const aVal = snap.as[1][j];
    drawNeuronCircle(ctx, nd.x, nd.y, nd.r, aVal, isSelected ? primaryColor : borderColor, isSelected ? 2.4 : 1.2);
    if (state.showNumbers && H1 <= 16) {
      ctx.fillStyle = textColor;
      ctx.font = "600 9.5px ui-monospace, SFMono-Regular, monospace";
      ctx.textAlign = "left";
      ctx.fillText(aVal.toFixed(2), nd.x + nd.r + 3, nd.y + 3);
    }

    state.h1Hitboxes.push({
      idx: j,
      x: tx - 2,
      y: Math.min(ty, nd.y - nd.r) - 2,
      w: ts + nd.r * 2 + 12,
      h: Math.max(ts, nd.r * 2) + 4,
    });
  }

  // Draw Hidden Layers 2..nHidden
  for (let l = 2; l <= nHidden; l++) {
    const nodes = nodePos[l];
    for (let j = 0; j < nodes.length; j++) {
      const nd = nodes[j];
      const aVal = snap.as[l][j];
      drawNeuronCircle(ctx, nd.x, nd.y, nd.r, aVal, borderColor, 1.2);
      if (state.showNumbers && nodes.length <= 16) {
        ctx.fillStyle = textColor;
        ctx.font = "600 9.5px ui-monospace, SFMono-Regular, monospace";
        ctx.textAlign = "left";
        ctx.fillText(aVal.toFixed(2), nd.x + nd.r + 3, nd.y + 3);
      }
    }
  }

  // Draw Output Layer (0..9) + softmax probability bars
  const probs = snap.as[nHidden + 1];
  let bestDigit = 0;
  for (let j = 1; j < 10; j++) if (probs[j] > probs[bestDigit]) bestDigit = j;

  for (let j = 0; j < 10; j++) {
    const nd = outPos[j];
    const p = probs[j];
    const isPred = j === bestDigit;
    const isTrue = j === snap.exampleLabel;
    const ring = isTrue ? okColor : isPred ? primaryColor : borderColor;
    drawNeuronCircle(ctx, nd.x, nd.y, nd.r, p, ring, isPred || isTrue ? 2.2 : 1.2);

    // Digit label inside circle
    ctx.fillStyle = p > 0.55 ? "#ffffff" : textColor;
    ctx.font = "700 11px ui-monospace, SFMono-Regular, monospace";
    ctx.textAlign = "center";
    ctx.fillText(String(j), nd.x, nd.y + 4);

    // Probability bar
    const barX = nd.x + nd.r + 10;
    const barW = 86;
    const barH = 12;
    ctx.fillStyle = isDark() ? "rgba(255,255,255,0.06)" : "rgba(15,23,42,0.06)";
    ctx.fillRect(barX, nd.y - barH / 2, barW, barH);

    ctx.fillStyle = isTrue ? okColor : isPred ? primaryColor : cssVar("--zero");
    ctx.fillRect(barX, nd.y - barH / 2, Math.max(1, barW * p), barH);

    // Percent text
    ctx.fillStyle = isPred || isTrue ? textColor : mutedColor;
    ctx.font = (isPred ? "700" : "500") + " 11px ui-monospace, SFMono-Regular, monospace";
    ctx.textAlign = "left";
    ctx.fillText(`${(p * 100).toFixed(1)}%${isTrue ? " ★" : ""}`, barX + barW + 6, nd.y + 4);
  }
}

function drawNeuronCircle(ctx, x, y, r, val, strokeColor, lineWidth) {
  const clamped = Math.max(-1, Math.min(1, val));
  const [cr, cg, cb] = divergingColor(clamped, 1.0);
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fillStyle = `rgb(${cr},${cg},${cb})`;
  ctx.fill();
  ctx.strokeStyle = strokeColor;
  ctx.lineWidth = lineWidth;
  ctx.stroke();
}

// ============================================================
// RENDERING: SINGLE-NEURON INSPECTOR
// ============================================================
function renderInspector() {
  const snap = state.snapshot;
  if (!snap || state.selectedNeuron === null) return;
  const j = state.selectedNeuron;
  const H1 = snap.layerSizes[1];
  if (j >= H1) return;

  els.inspTitle.textContent = `Single-Neuron Inspector · Hidden 1, Neuron #${j + 1} of ${H1}`;

  const W0 = snap.W[0];
  const wTile = new Float32Array(784);
  const prodTile = new Float32Array(784);
  let maxW = 0.05;
  let maxP = 0.05;
  let dot = 0;

  for (let p = 0; p < 784; p++) {
    const w = W0[p * H1 + j];
    const x = snap.examplePixels[p];
    const pr = w * x;
    wTile[p] = w;
    prodTile[p] = pr;
    dot += pr;
    if (Math.abs(w) > maxW) maxW = Math.abs(w);
    if (Math.abs(pr) > maxP) maxP = Math.abs(pr);
  }
  const b = snap.B[0][j];
  const z = snap.zs[0][j];
  const a = snap.as[1][j];

  const ctxIn = els.inspInput.getContext("2d");
  drawDigitToCanvas(ctxIn, snap.examplePixels, 0, 0, 112);

  const ctxW = els.inspWeights.getContext("2d");
  drawDivergingTileToCanvas(ctxW, wTile, maxW, 0, 0, 112);

  const ctxP = els.inspProduct.getContext("2d");
  drawDivergingTileToCanvas(ctxP, prodTile, maxP, 0, 0, 112);

  els.inspDot.textContent = (dot >= 0 ? "+" : "") + dot.toFixed(3);
  els.inspBias.textContent = (b >= 0 ? "+" : "") + b.toFixed(3);
  els.inspZ.textContent = (z >= 0 ? "+" : "") + z.toFixed(3);
  els.inspA.textContent = a.toFixed(4);

  const actName = snap.cfg.activation;
  els.inspCurveLabel.textContent =
    actName === "relu" ? "ReLU max(0, z)" : actName === "tanh" ? "Tanh tanh(z)" : "Sigmoid σ(z)";
  drawActivationCurve(els.inspCurve, actName, z, a);
}

function drawActivationCurve(canvas, actType, zVal, aVal) {
  const ctx = canvas.getContext("2d");
  const w = canvas.width;
  const h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  const padL = 26, padR = 12, padT = 12, padB = 22;
  const pw = w - padL - padR;
  const ph = h - padT - padB;
  const zMin = -6, zMax = 6;
  const yMin = actType === "tanh" ? -1.1 : -0.1;
  const yMax = actType === "relu" ? 6.0 : 1.1;

  const toX = (z) => padL + ((Math.max(zMin, Math.min(zMax, z)) - zMin) / (zMax - zMin)) * pw;
  const toY = (y) => padT + (1 - (Math.max(yMin, Math.min(yMax, y)) - yMin) / (yMax - yMin)) * ph;

  // Axes
  ctx.strokeStyle = cssVar("--border-strong");
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(padL, toY(0));
  ctx.lineTo(w - padR, toY(0));
  ctx.moveTo(toX(0), padT);
  ctx.lineTo(toX(0), h - padB);
  ctx.stroke();

  // Curve
  ctx.strokeStyle = cssVar("--primary");
  ctx.lineWidth = 2;
  ctx.beginPath();
  for (let i = 0; i <= 100; i++) {
    const z = zMin + (i / 100) * (zMax - zMin);
    const y = actType === "relu" ? Math.max(0, z) : actType === "tanh" ? Math.tanh(z) : 1 / (1 + Math.exp(-z));
    const px = toX(z), py = toY(y);
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.stroke();

  // Crosshair & dot at (zVal, aVal)
  const dx = toX(zVal);
  const dy = toY(aVal);
  ctx.save();
  ctx.setLineDash([3, 3]);
  ctx.strokeStyle = cssVar("--neg");
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(dx, toY(0));
  ctx.lineTo(dx, dy);
  ctx.lineTo(toX(0), dy);
  ctx.stroke();
  ctx.restore();

  ctx.beginPath();
  ctx.arc(dx, dy, 4.5, 0, Math.PI * 2);
  ctx.fillStyle = cssVar("--neg");
  ctx.fill();

  ctx.fillStyle = cssVar("--text-muted");
  ctx.font = "600 10px ui-monospace, SFMono-Regular, monospace";
  ctx.textAlign = "center";
  ctx.fillText(`z = ${zVal.toFixed(2)}`, w / 2, h - 6);
}

// ============================================================
// RENDERING: LOSS & ACCURACY CHARTS
// ============================================================
function drawLineChart(canvas, seriesA, seriesB, yMin, yMax, suffix) {
  const { ctx, w, h } = prepCanvas(canvas);
  ctx.clearRect(0, 0, w, h);

  const padL = 42, padR = 14, padT = 14, padB = 26;
  const pw = w - padL - padR;
  const ph = h - padT - padB;
  const muted = cssVar("--text-muted");
  const grid = cssVar("--border");

  const hist = state.snapshot ? state.snapshot.history : [];
  const maxX = Math.max(1, hist.length > 0 ? hist[hist.length - 1].x : 1);

  // Grid & Y labels
  ctx.font = "500 10.5px ui-monospace, SFMono-Regular, monospace";
  ctx.fillStyle = muted;
  ctx.strokeStyle = grid;
  ctx.lineWidth = 1;
  const ticks = 4;
  for (let i = 0; i <= ticks; i++) {
    const t = i / ticks;
    const val = yMin + (1 - t) * (yMax - yMin);
    const y = padT + t * ph;
    ctx.beginPath();
    ctx.moveTo(padL, y);
    ctx.lineTo(w - padR, y);
    ctx.stroke();
    ctx.textAlign = "right";
    ctx.fillText(val.toFixed(suffix === "%" ? 0 : 1) + suffix, padL - 6, y + 3.5);
  }

  // X label
  ctx.textAlign = "center";
  ctx.fillText("Epoch (0 → " + maxX.toFixed(1) + ")", padL + pw / 2, h - 7);

  if (hist.length < 1) return;
  const toX = (x) => padL + (x / maxX) * pw;
  const toY = (v) => padT + (1 - (Math.max(yMin, Math.min(yMax, v)) - yMin) / (yMax - yMin)) * ph;

  const drawCurve = (getter, color) => {
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.beginPath();
    hist.forEach((pt, idx) => {
      const x = toX(pt.x);
      const y = toY(getter(pt));
      if (idx === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.stroke();
    if (hist.length === 1) {
      const pt = hist[0];
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(toX(pt.x), toY(getter(pt)), 3.5, 0, Math.PI * 2);
      ctx.fill();
    }
  };

  drawCurve(seriesA, cssVar("--train-line"));
  drawCurve(seriesB, cssVar("--test-line"));
}

function drawCharts() {
  const hist = state.snapshot ? state.snapshot.history : [];
  let maxLoss = 2.6;
  for (const pt of hist) {
    if (pt.trainLoss > maxLoss) maxLoss = pt.trainLoss;
    if (pt.testLoss > maxLoss) maxLoss = pt.testLoss;
  }
  maxLoss = Math.ceil(maxLoss * 2) / 2;
  drawLineChart(els.lossChart, (p) => p.trainLoss, (p) => p.testLoss, 0, maxLoss, "");
  drawLineChart(els.accChart, (p) => p.trainAcc * 100, (p) => p.testAcc * 100, 0, 100, "%");
}

// ============================================================
// TAB 2: BACKPROP WALKTHROUGH (9 STEPS FOR 2 HIDDEN LAYERS)
// ============================================================
function buildBackpropSteps(bp) {
  const nHidden = bp.layerSizes.length - 2;
  const steps = [];
  const actSym = bp.activation === "relu" ? "ReLU" : bp.activation === "tanh" ? "tanh" : "σ";
  const probs = bp.as[bp.as.length - 1];
  let pred = 0;
  for (let j = 1; j < 10; j++) if (probs[j] > probs[pred]) pred = j;

  // 1. Input
  let activePx = 0;
  for (const v of bp.pixels) if (v > 0.1) activePx++;
  steps.push({
    phase: "fwd",
    short: "1. Input",
    title: "Input image (784 pixels)",
    layerHighlight: 0,
    arrowFrom: null,
    arrowTo: null,
    desc: `We flatten this 28×28 handwritten "${bp.label}" into a vector x of 784 numbers between 0 (background) and 1 (ink).`,
    formula: "x ∈ [0, 1]^784",
    numbersHtml: `
      <div class="math-row"><span>True label y</span><strong class="mono">${bp.label}</strong></div>
      <div class="math-row"><span>Active ink pixels (&gt; 0.1)</span><strong class="mono">${activePx} / 784</strong></div>
      <div class="math-row"><span>Max pixel intensity</span><strong class="mono">1.00</strong></div>
    `,
  });

  // 2..nHidden+1: Forward hidden layers
  for (let l = 1; l <= nHidden; l++) {
    const z = bp.zs[l - 1];
    const a = bp.as[l];
    const topIdx = argmaxAbs(a);
    steps.push({
      phase: "fwd",
      short: `${steps.length + 1}. Fwd H${l}`,
      title: `Forward · Hidden Layer ${l}`,
      layerHighlight: l,
      arrowFrom: l - 1,
      arrowTo: l,
      desc: `Each of the ${bp.layerSizes[l]} neurons multiplies the previous layer by its weights, adds its bias, and applies ${actSym}.`,
      formula: `z^(${l}) = W^(${l}) · a^(${l - 1}) + b^(${l})\na^(${l}) = ${actSym}(z^(${l}))`,
      numbersHtml: `
        <div class="math-row"><span>Strongest neuron</span><strong class="mono">H${l} #${topIdx + 1} (a = ${a[topIdx].toFixed(3)})</strong></div>
        <div class="math-row"><span>Sample pre-activation z[0]</span><strong class="mono">${z[0].toFixed(3)}</strong></div>
        <div class="math-row"><span>Mean activation</span><strong class="mono">${mean(a).toFixed(3)}</strong></div>
      `,
    });
  }

  // Forward output
  const outZ = bp.zs[nHidden];
  steps.push({
    phase: "fwd",
    short: `${steps.length + 1}. Output`,
    title: "Forward · Output & Softmax",
    layerHighlight: nHidden + 1,
    arrowFrom: nHidden,
    arrowTo: nHidden + 1,
    desc: `The final layer produces 10 raw scores (logits). Softmax turns them into probabilities that sum to 100%.`,
    formula: "p_j = exp(z_j) / Σ_k exp(z_k)",
    numbersHtml: `
      <div class="math-row"><span>Predicted digit</span><strong class="mono">${pred} (${(probs[pred] * 100).toFixed(1)}%)</strong></div>
      <div class="math-row"><span>Prob on true digit (${bp.label})</span><strong class="mono">${(probs[bp.label] * 100).toFixed(1)}%</strong></div>
      <div class="math-row"><span>Top logit z[${pred}]</span><strong class="mono">${outZ[pred].toFixed(3)}</strong></div>
    `,
  });

  // Loss
  steps.push({
    phase: "loss",
    short: `${steps.length + 1}. Loss`,
    title: "Cross-Entropy Loss",
    layerHighlight: nHidden + 1,
    arrowFrom: null,
    arrowTo: null,
    desc: `Cross-entropy scores how surprised the network was by the true label "${bp.label}". Higher confidence on the right digit means lower loss.`,
    formula: `L = −ln( p(y = ${bp.label}) )`,
    numbersHtml: `
      <div class="math-row"><span>p(true = ${bp.label})</span><strong class="mono">${probs[bp.label].toFixed(4)}</strong></div>
      <div class="math-row accent"><span>Loss L = −ln(p)</span><strong class="mono">${bp.loss.toFixed(4)}</strong></div>
    `,
  });

  // Backward Output
  const outDelta = bp.deltas[nHidden];
  steps.push({
    phase: "bwd",
    short: `${steps.length + 1}. Bwd Out`,
    title: "Backward · Output Error δ",
    layerHighlight: nHidden + 1,
    arrowFrom: nHidden + 1,
    arrowTo: nHidden,
    desc: `With Softmax + Cross-Entropy, the output error simplifies cleanly to predicted probability minus one-hot target.`,
    formula: "δ^(out) = p − y_onehot",
    numbersHtml: `
      <div class="math-row"><span>δ on true digit (${bp.label})</span><strong class="mono">${outDelta[bp.label].toFixed(4)}</strong></div>
      <div class="math-row"><span>δ on predicted (${pred})</span><strong class="mono">${outDelta[pred].toFixed(4)}</strong></div>
      <div class="math-row"><span>Max |δ|</span><strong class="mono">${maxAbs(outDelta).toFixed(4)}</strong></div>
    `,
  });

  // Backward Hidden layers (reverse)
  for (let l = nHidden; l >= 1; l--) {
    const d = bp.deltas[l - 1];
    steps.push({
      phase: "bwd",
      short: `${steps.length + 1}. Bwd H${l}`,
      title: `Backward · Hidden Layer ${l}`,
      layerHighlight: l,
      arrowFrom: l,
      arrowTo: l - 1,
      desc: `Errors flow backward through the transpose of the next layer's weights, scaled by the slope ${actSym}'(z) of each neuron.`,
      formula: `δ^(${l}) = (W^(${l + 1})ᵀ · δ^(${l + 1})) ⊙ ${actSym}'(z^(${l}))\n∂L/∂W^(${l}) = a^(${l - 1})ᵀ · δ^(${l})`,
      numbersHtml: `
        <div class="math-row"><span>Max |δ| in H${l}</span><strong class="mono">${maxAbs(d).toFixed(5)}</strong></div>
        <div class="math-row"><span>Mean |δ| in H${l}</span><strong class="mono">${meanAbs(d).toFixed(5)}</strong></div>
      `,
    });
  }

  // Final step: Update
  const rows = bp.sampleUpdates
    .map(
      (u) =>
        `<tr><td class="mono">${u.label}</td><td class="mono">${u.wOld.toFixed(4)}</td><td class="mono">${u.grad.toFixed(4)}</td><td class="mono">${u.wNew.toFixed(4)}</td></tr>`
    )
    .join("");
  steps.push({
    phase: "bwd",
    short: `${steps.length + 1}. Update`,
    title: "Weight Update (Gradient Descent)",
    layerHighlight: -1, // all
    arrowFrom: null,
    arrowTo: null,
    desc: `Every weight takes a small step opposite its gradient, scaled by learning rate η = ${bp.lr}. Sample weights with the largest gradients on this digit:`,
    formula: `W ← W − ${bp.lr} · (∂L/∂W)`,
    numbersHtml: `
      <table class="bp-table">
        <thead><tr><th>Weight</th><th>Before</th><th>∂L/∂W</th><th>After</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>
    `,
  });

  return steps;
}

function argmaxAbs(arr) {
  let idx = 0;
  for (let i = 1; i < arr.length; i++) if (Math.abs(arr[i]) > Math.abs(arr[idx])) idx = i;
  return idx;
}
function maxAbs(arr) {
  let m = 0;
  for (const v of arr) if (Math.abs(v) > m) m = Math.abs(v);
  return m;
}
function mean(arr) {
  let s = 0;
  for (const v of arr) s += v;
  return s / (arr.length || 1);
}
function meanAbs(arr) {
  let s = 0;
  for (const v of arr) s += Math.abs(v);
  return s / (arr.length || 1);
}

function renderBackprop() {
  const bp = state.bpData;
  if (!bp) return;
  if (state.bpStep >= state.bpSteps.length) state.bpStep = 0;
  const st = state.bpSteps[state.bpStep];

  els.bpExampleMeta.textContent = `Training example #${bp.exampleIdx} · True digit: ${bp.label} · Loss: ${bp.loss.toFixed(3)}`;

  // Pills
  els.bpStepsBar.innerHTML = "";
  state.bpSteps.forEach((s, idx) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = `bp-pill phase-${s.phase}${idx === state.bpStep ? " active" : ""}`;
    b.textContent = s.short;
    b.addEventListener("click", () => {
      state.bpStep = idx;
      renderBackprop();
    });
    els.bpStepsBar.appendChild(b);
  });

  const phaseLabel = st.phase === "fwd" ? "Forward" : st.phase === "loss" ? "Loss" : "Backward";
  els.bpStepBadge.textContent = `Step ${state.bpStep + 1} of ${state.bpSteps.length} · ${phaseLabel}`;
  els.bpStepTitle.textContent = st.title;
  els.bpStepDesc.textContent = st.desc;
  els.bpStepFormula.textContent = st.formula;
  els.bpStepNumbers.innerHTML = st.numbersHtml;

  drawBackpropCanvas(bp, st);
}

function drawBackpropCanvas(bp, st) {
  const { ctx, w, h } = prepCanvas(els.bpCanvas);
  ctx.clearRect(0, 0, w, h);

  const sizes = bp.layerSizes;
  const nCols = sizes.length; // Input + Hidden... + Output
  const padLeft = 64;
  const padRight = 92;
  const topPad = 40;
  const botPad = 32;
  const usableH = h - topPad - botPad;
  const colSpan = (w - padLeft - padRight) / (nCols - 1);

  const activeColor =
    st.phase === "fwd" ? cssVar("--fwd") : st.phase === "loss" ? cssVar("--loss") : cssVar("--bwd");
  const mutedColor = cssVar("--text-muted");
  const borderColor = cssVar("--border-strong");
  const textColor = cssVar("--text");

  const colXs = [];
  for (let c = 0; c < nCols; c++) colXs.push(padLeft + c * colSpan);

  // Draw directional arrow between arrowFrom and arrowTo
  if (st.arrowFrom !== null && st.arrowTo !== null) {
    const x1 = colXs[st.arrowFrom];
    const x2 = colXs[st.arrowTo];
    const ay = 20;
    ctx.strokeStyle = activeColor;
    ctx.fillStyle = activeColor;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(x1, ay);
    ctx.lineTo(x2, ay);
    ctx.stroke();
    const dir = x2 > x1 ? 1 : -1;
    ctx.beginPath();
    ctx.moveTo(x2, ay);
    ctx.lineTo(x2 - dir * 9, ay - 5);
    ctx.lineTo(x2 - dir * 9, ay + 5);
    ctx.closePath();
    ctx.fill();
  }

  // Draw connections
  const nodePos = [];
  for (let c = 0; c < nCols; c++) {
    const arr = [];
    if (c === 0) {
      arr.push({ x: colXs[0], y: topPad + usableH / 2, r: 44 });
    } else {
      const shown = Math.min(sizes[c], 12);
      const stepY = usableH / shown;
      const r = Math.min(11, stepY * 0.34);
      for (let j = 0; j < shown; j++) {
        arr.push({ x: colXs[c], y: topPad + stepY * (j + 0.5), r });
      }
    }
    nodePos.push(arr);
  }

  for (let c = 0; c < nCols - 1; c++) {
    const isArrowEdge =
      (st.arrowFrom === c && st.arrowTo === c + 1) ||
      (st.arrowFrom === c + 1 && st.arrowTo === c) ||
      st.layerHighlight === -1;
    ctx.strokeStyle = isArrowEdge ? activeColor : borderColor;
    ctx.globalAlpha = isArrowEdge ? 0.55 : 0.16;
    ctx.lineWidth = isArrowEdge ? 1.5 : 0.8;
    for (const a of nodePos[c]) {
      for (const b of nodePos[c + 1]) {
        ctx.beginPath();
        ctx.moveTo(a.x + (c === 0 ? 44 : a.r), a.y);
        ctx.lineTo(b.x - b.r, b.y);
        ctx.stroke();
      }
    }
  }
  ctx.globalAlpha = 1;

  // Draw Input image
  const imgSize = 84;
  const ix = colXs[0] - imgSize / 2;
  const iy = topPad + usableH / 2 - imgSize / 2;
  drawDigitToCanvas(ctx, bp.pixels, ix, iy, imgSize);
  const inputActive = st.layerHighlight === 0 || st.layerHighlight === -1;
  ctx.strokeStyle = inputActive ? activeColor : borderColor;
  ctx.lineWidth = inputActive ? 3 : 1.5;
  ctx.strokeRect(ix - 1, iy - 1, imgSize + 2, imgSize + 2);

  // Draw layer nodes & captions
  for (let c = 0; c < nCols; c++) {
    const isHi = st.layerHighlight === c || st.layerHighlight === -1;
    const label = c === 0 ? "Input (784)" : c === nCols - 1 ? "Output (10)" : `Hidden ${c} (${sizes[c]})`;
    ctx.fillStyle = isHi ? activeColor : mutedColor;
    ctx.font = (isHi ? "700" : "600") + " 12px -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(label, colXs[c], h - 10);

    if (c === 0) continue;
    const nodes = nodePos[c];
    const values = st.phase === "bwd" && c > 0 ? bp.deltas[c - 1] : bp.as[c];
    const mAbs = Math.max(0.1, maxAbs(values));
    for (let j = 0; j < nodes.length; j++) {
      const nd = nodes[j];
      drawNeuronCircle(ctx, nd.x, nd.y, nd.r, values[j] / mAbs, isHi ? activeColor : borderColor, isHi ? 2.4 : 1.2);
      if (c === nCols - 1) {
        ctx.fillStyle = textColor;
        ctx.font = "700 10.5px ui-monospace, SFMono-Regular, monospace";
        ctx.textAlign = "left";
        const p = bp.as[c][j];
        ctx.fillText(`${j}: ${(p * 100).toFixed(0)}%${j === bp.label ? " ★" : ""}`, nd.x + nd.r + 6, nd.y + 4);
      }
    }
  }
}

function stopBpAuto() {
  if (state.bpTimer) {
    clearInterval(state.bpTimer);
    state.bpTimer = null;
  }
  els.bpPlay.textContent = "▶ Auto-step";
}

els.bpPrev.addEventListener("click", () => {
  if (!state.bpSteps.length) return;
  stopBpAuto();
  state.bpStep = (state.bpStep - 1 + state.bpSteps.length) % state.bpSteps.length;
  renderBackprop();
});
els.bpNext.addEventListener("click", () => {
  if (!state.bpSteps.length) return;
  stopBpAuto();
  state.bpStep = (state.bpStep + 1) % state.bpSteps.length;
  renderBackprop();
});
els.bpPlay.addEventListener("click", () => {
  if (state.bpTimer) {
    stopBpAuto();
    return;
  }
  els.bpPlay.textContent = "⏸ Pause";
  state.bpTimer = setInterval(() => {
    if (!state.bpSteps.length) return;
    state.bpStep = (state.bpStep + 1) % state.bpSteps.length;
    renderBackprop();
  }, 1600);
});
els.bpNew.addEventListener("click", () => {
  stopBpAuto();
  state.bpStep = 0;
  worker.postMessage({ type: "getBackprop" });
});

// ============================================================
// TAB 3: TEST (DRAWING PAD + MNIST CENTERING + TEST GRID)
// ============================================================
const drawCtx = els.drawCanvas.getContext("2d");
let isDrawing = false;
let lastPt = null;

function clearDrawPad() {
  drawCtx.fillStyle = "#0d0f17";
  drawCtx.fillRect(0, 0, els.drawCanvas.width, els.drawCanvas.height);
  const pctx = els.drawPreview.getContext("2d");
  pctx.fillStyle = "#0d0f17";
  pctx.fillRect(0, 0, 112, 112);
  state.drawHasInk = false;
}
clearDrawPad();

function getCanvasPoint(ev) {
  const rect = els.drawCanvas.getBoundingClientRect();
  return {
    x: ((ev.clientX - rect.left) / rect.width) * els.drawCanvas.width,
    y: ((ev.clientY - rect.top) / rect.height) * els.drawCanvas.height,
  };
}

els.drawCanvas.addEventListener("pointerdown", (ev) => {
  ev.preventDefault();
  els.drawCanvas.setPointerCapture(ev.pointerId);
  isDrawing = true;
  lastPt = getCanvasPoint(ev);
  drawCtx.fillStyle = "#ffffff";
  drawCtx.beginPath();
  drawCtx.arc(lastPt.x, lastPt.y, 11, 0, Math.PI * 2);
  drawCtx.fill();
  state.drawHasInk = true;
  state.selectedTestIdx = null;
  highlightSelectedTestItem();
  runDrawPrediction();
});

els.drawCanvas.addEventListener("pointermove", (ev) => {
  if (!isDrawing) return;
  ev.preventDefault();
  const pt = getCanvasPoint(ev);
  drawCtx.strokeStyle = "#ffffff";
  drawCtx.lineWidth = 22;
  drawCtx.lineCap = "round";
  drawCtx.lineJoin = "round";
  drawCtx.beginPath();
  drawCtx.moveTo(lastPt.x, lastPt.y);
  drawCtx.lineTo(pt.x, pt.y);
  drawCtx.stroke();
  lastPt = pt;
  runDrawPrediction();
});

const endDraw = () => {
  isDrawing = false;
  lastPt = null;
};
els.drawCanvas.addEventListener("pointerup", endDraw);
els.drawCanvas.addEventListener("pointercancel", endDraw);

els.btnClearDraw.addEventListener("click", () => {
  clearDrawPad();
  els.testSourceLabel.textContent = "Draw a digit or click any test image below";
  els.predDigit.textContent = "—";
  els.predConf.textContent = "—";
  renderPredBars(new Array(10).fill(0), -1, null);
});

// MNIST-style bounding box + 20x20 fit + center-of-mass shift inside 28x28
function preprocessDrawnDigit() {
  const srcW = els.drawCanvas.width;
  const srcH = els.drawCanvas.height;
  const img = drawCtx.getImageData(0, 0, srcW, srcH).data;

  let minX = srcW, minY = srcH, maxX = -1, maxY = -1;
  for (let y = 0; y < srcH; y++) {
    for (let x = 0; x < srcW; x++) {
      const v = img[(y * srcW + x) * 4]; // R channel (white on #0d0f17 -> >30 is ink)
      if (v > 35) {
        if (x < minX) minX = x;
        if (x > maxX) maxX = x;
        if (y < minY) minY = y;
        if (y > maxY) maxY = y;
      }
    }
  }
  const out = new Float32Array(784);
  if (maxX < minX) return out;

  const bw = maxX - minX + 1;
  const bh = maxY - minY + 1;
  const scale = 20 / Math.max(bw, bh);
  const nw = Math.max(1, Math.round(bw * scale));
  const nh = Math.max(1, Math.round(bh * scale));

  // Step 1: draw scaled crop into 28x28 centered by bounding box
  const tmp1 = document.createElement("canvas");
  tmp1.width = 28;
  tmp1.height = 28;
  const t1 = tmp1.getContext("2d");
  t1.fillStyle = "#000000";
  t1.fillRect(0, 0, 28, 28);
  t1.imageSmoothingEnabled = true;
  t1.drawImage(els.drawCanvas, minX, minY, bw, bh, Math.round((28 - nw) / 2), Math.round((28 - nh) / 2), nw, nh);

  // Step 2: compute center of mass and shift to (14, 14)
  const d1 = t1.getImageData(0, 0, 28, 28).data;
  let sumM = 0, sumX = 0, sumY = 0;
  for (let y = 0; y < 28; y++) {
    for (let x = 0; x < 28; x++) {
      const val = Math.max(0, (d1[(y * 28 + x) * 4] - 15) / 240);
      sumM += val;
      sumX += x * val;
      sumY += y * val;
    }
  }
  const shiftX = sumM > 0 ? Math.round(14 - sumX / sumM) : 0;
  const shiftY = sumM > 0 ? Math.round(14 - sumY / sumM) : 0;

  const tmp2 = document.createElement("canvas");
  tmp2.width = 28;
  tmp2.height = 28;
  const t2 = tmp2.getContext("2d");
  t2.fillStyle = "#000000";
  t2.fillRect(0, 0, 28, 28);
  t2.drawImage(tmp1, shiftX, shiftY);

  const d2 = t2.getImageData(0, 0, 28, 28).data;
  for (let i = 0; i < 784; i++) {
    out[i] = Math.max(0, Math.min(1, (d2[i * 4] - 15) / 240));
  }
  return out;
}

function runDrawPrediction() {
  const px = preprocessDrawnDigit();
  const pctx = els.drawPreview.getContext("2d");
  drawDigitToCanvas(pctx, px, 0, 0, 112);
  const reqId = ++state.predReqId;
  worker.postMessage({ type: "predict", requestId: reqId, source: "draw", pixels: Array.from(px) });
}

function renderPredBars(probs, pred, trueLabel) {
  els.predBars.innerHTML = "";
  for (let d = 0; d < 10; d++) {
    const p = probs[d] || 0;
    const row = document.createElement("div");
    row.className = "pred-row" + (d === pred ? " top" : "") + (trueLabel === d ? " true-label" : "");
    row.innerHTML = `
      <span class="pred-lbl mono">${d}</span>
      <div class="pred-bar-track"><div class="pred-bar-fill" style="width:${(p * 100).toFixed(1)}%"></div></div>
      <span class="pred-pct mono">${(p * 100).toFixed(1)}%</span>
    `;
    els.predBars.appendChild(row);
  }
}
renderPredBars(new Array(10).fill(0), -1, null);

function requestTestGrid(shuffle) {
  const indices = !shuffle && state.testGridItems.length > 0 ? state.testGridItems.map((it) => it.testIdx) : [];
  worker.postMessage({ type: "getTestGrid", count: 30, indices });
}

els.btnShuffleTest.addEventListener("click", () => {
  state.selectedTestIdx = null;
  requestTestGrid(true);
});

function highlightSelectedTestItem() {
  els.testGrid.querySelectorAll(".test-item").forEach((el) => {
    el.classList.toggle("selected", Number(el.dataset.testIdx) === state.selectedTestIdx);
  });
}

function renderTestGrid(items) {
  state.testGridItems = items;
  let correct = 0;
  for (const it of items) if (it.pred === it.label) correct++;
  els.testGridSummary.textContent = `Showing ${items.length} unseen digits · ${correct}/${items.length} correct (${((correct / items.length) * 100).toFixed(0)}%). Click any digit to inspect.`;

  els.testGrid.innerHTML = "";
  items.forEach((it) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "test-item" + (it.testIdx === state.selectedTestIdx ? " selected" : "");
    btn.dataset.testIdx = String(it.testIdx);

    const c = document.createElement("canvas");
    c.width = 56;
    c.height = 56;
    drawDigitToCanvas(c.getContext("2d"), it.pixels, 0, 0, 56);

    const badge = document.createElement("span");
    const ok = it.pred === it.label;
    badge.className = "test-badge mono " + (ok ? "ok" : "err");
    badge.textContent = ok ? `✓ ${it.label}` : `${it.pred} ≠ ${it.label}`;

    btn.appendChild(c);
    btn.appendChild(badge);
    btn.addEventListener("click", () => {
      state.selectedTestIdx = it.testIdx;
      highlightSelectedTestItem();
      const pctx = els.drawPreview.getContext("2d");
      drawDigitToCanvas(pctx, it.pixels, 0, 0, 112);
      els.testSourceLabel.textContent = `Held-out test image #${it.testIdx} · True label: ${it.label}`;
      els.predDigit.textContent = String(it.pred);
      els.predConf.textContent = `${(it.conf * 100).toFixed(1)}%`;
      renderPredBars(it.probs, it.pred, it.label);
    });
    els.testGrid.appendChild(btn);
  });
}

// ============================================================
// WORKER MESSAGE HANDLER
// ============================================================
worker.onmessage = (e) => {
  const msg = e.data || {};
  if (msg.type === "ready") {
    state.ready = true;
    els.statusBadge.textContent = `Ready · ${msg.nTrain.toLocaleString()} train / ${msg.nTest.toLocaleString()} test`;
    els.statusBadge.classList.remove("loading", "error");
    els.btnPlay.disabled = false;
    els.btnStep.disabled = false;
    els.btnEpoch.disabled = false;
  } else if (msg.type === "error") {
    els.statusBadge.textContent = "Error: " + msg.message;
    els.statusBadge.classList.remove("loading");
    els.statusBadge.classList.add("error");
  } else if (msg.type === "snapshot") {
    state.snapshot = msg;
    const epochFloat = msg.epoch + msg.cursor / (msg.nTrain || 1);
    els.mEpoch.textContent = epochFloat.toFixed(2);
    els.mExamples.textContent = `${msg.totalExamples.toLocaleString()} / ${msg.nTrain.toLocaleString()}`;
    els.mTestAcc.textContent = `${(msg.testAcc * 100).toFixed(1)}%`;
    els.mTestLoss.textContent = msg.testLoss.toFixed(3);
    els.mTrainLoss.textContent = msg.trainLoss.toFixed(3);
    els.btnPlay.textContent = msg.isPlaying ? "⏸ Pause" : "▶ Play";

    if (state.activeTab === "train") {
      drawNetworkDiagram();
      drawCharts();
      if (state.selectedNeuron !== null) renderInspector();
    }
  } else if (msg.type === "backprop") {
    state.bpData = msg;
    state.bpSteps = buildBackpropSteps(msg);
    renderBackprop();
  } else if (msg.type === "prediction") {
    if (msg.requestId !== state.predReqId) return;
    els.testSourceLabel.textContent = "Live from your drawing pad (28×28 centered)";
    els.predDigit.textContent = String(msg.pred);
    els.predConf.textContent = `${(msg.probs[msg.pred] * 100).toFixed(1)}%`;
    renderPredBars(msg.probs, msg.pred, msg.trueLabel);
  } else if (msg.type === "testGrid") {
    renderTestGrid(msg.items);
  }
};

function redrawAll() {
  if (state.activeTab === "train") {
    drawNetworkDiagram();
    drawCharts();
    if (state.selectedNeuron !== null) renderInspector();
  } else if (state.activeTab === "backprop" && state.bpData) {
    renderBackprop();
  } else if (state.activeTab === "test") {
    if (state.testGridItems.length > 0) renderTestGrid(state.testGridItems);
    if (state.drawHasInk) runDrawPrediction();
  }
}

window.addEventListener("resize", () => {
  redrawAll();
});

// Boot
updateArchSummary();
worker.postMessage({ type: "init" });
