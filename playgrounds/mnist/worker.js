// Web Worker: MNIST dataset loader + plain mini-batch SGD MLP
let nTrain = 0;
let nTest = 0;
let trainLabels = null;
let testLabels = null;
let trainPacked = null; // Uint8Array, 392 bytes per image (2 nibbles/byte)
let testPacked = null;
let trainOrder = null;

const NIBBLE_LUT = new Float32Array(16);
for (let i = 0; i < 16; i++) NIBBLE_LUT[i] = i / 15.0;

// Model state
let cfg = {
  hiddenLayers: 2,
  hiddenSize: 16,
  activation: "sigmoid",
  lr: 0.3,
  batchSize: 16,
};

let layerSizes = [];
let W = []; // Float32Array per layer: [inSize * outSize], row-major [i * outSize + j]
let B = []; // Float32Array per layer: [outSize]
let dW = [];
let dB = [];

let epoch = 0;
let cursor = 0;
let totalExamples = 0;
let stepCount = 0;
let lastTrainLoss = 0;
let lastTrainAcc = 0;
let lastTestLoss = 0;
let lastTestAcc = 0;
let history = []; // { x: epochFloat, trainLoss, testLoss, trainAcc, testAcc }

let currentExampleIdx = 0;
let currentExamplePixels = new Float32Array(784);
let currentExampleLabel = 0;

// Training loop state
let isPlaying = false;
let stopAtEpochTarget = null;
let speed = "medium"; // slow | medium | fast | max
let loopTimer = null;

// Seeded PRNG (Mulberry32) for reproducible shuffles & clean inits
let rngState = 1337;
function rand() {
  rngState = (rngState + 0x6d2b79f5) | 0;
  let t = Math.imul(rngState ^ (rngState >>> 15), 1 | rngState);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
function randn() {
  let u = 0, v = 0;
  while (u === 0) u = rand();
  while (v === 0) v = rand();
  return Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
}

function decodeImage(packed, idx, out) {
  const base = idx * 392;
  for (let k = 0; k < 392; k++) {
    const byte = packed[base + k];
    out[k * 2] = NIBBLE_LUT[byte >>> 4];
    out[k * 2 + 1] = NIBBLE_LUT[byte & 0x0f];
  }
  return out;
}

function act(z, type) {
  if (type === "relu") return z > 0 ? z : 0;
  if (type === "tanh") return Math.tanh(z);
  const c = z < -20 ? -20 : z > 20 ? 20 : z;
  return 1.0 / (1.0 + Math.exp(-c));
}

function actDerivFromA(a, z, type) {
  if (type === "relu") return z > 0 ? 1.0 : 0.0;
  if (type === "tanh") return 1.0 - a * a;
  return a * (1.0 - a);
}

function buildModel(resetSeed = true) {
  if (resetSeed) rngState = (Date.now() & 0xfffffff) ^ 0x5a5a5a5a;
  layerSizes = [784];
  for (let i = 0; i < cfg.hiddenLayers; i++) layerSizes.push(cfg.hiddenSize);
  layerSizes.push(10);

  const L = layerSizes.length - 1;
  W = new Array(L);
  B = new Array(L);
  dW = new Array(L);
  dB = new Array(L);

  for (let l = 0; l < L; l++) {
    const fanIn = layerSizes[l];
    const fanOut = layerSizes[l + 1];
    const w = new Float32Array(fanIn * fanOut);
    const b = new Float32Array(fanOut);
    const std =
      cfg.activation === "relu" && l < L - 1
        ? Math.sqrt(2.0 / fanIn)
        : Math.sqrt(2.0 / (fanIn + fanOut));
    for (let k = 0; k < w.length; k++) w[k] = randn() * std;
    W[l] = w;
    B[l] = b;
    dW[l] = new Float32Array(fanIn * fanOut);
    dB[l] = new Float32Array(fanOut);
  }

  epoch = 0;
  cursor = 0;
  totalExamples = 0;
  stepCount = 0;
  history = [];
  shuffleTrainOrder();

  currentExampleIdx = trainOrder[0] || 0;
  if (trainPacked) {
    decodeImage(trainPacked, currentExampleIdx, currentExamplePixels);
    currentExampleLabel = trainLabels[currentExampleIdx];
    const ev = evaluateTest(nTest);
    lastTestLoss = ev.loss;
    lastTestAcc = ev.acc;
    const trEv = evaluateTrainSample(400);
    lastTrainLoss = trEv.loss;
    lastTrainAcc = trEv.acc;
    history.push({
      x: 0,
      trainLoss: lastTrainLoss,
      testLoss: lastTestLoss,
      trainAcc: lastTrainAcc,
      testAcc: lastTestAcc,
    });
  }
}

function shuffleTrainOrder() {
  if (!nTrain) return;
  if (!trainOrder || trainOrder.length !== nTrain) {
    trainOrder = new Int32Array(nTrain);
    for (let i = 0; i < nTrain; i++) trainOrder[i] = i;
  }
  for (let i = nTrain - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    const tmp = trainOrder[i];
    trainOrder[i] = trainOrder[j];
    trainOrder[j] = tmp;
  }
}

function forwardSingle(pixels) {
  const L = W.length;
  const zs = new Array(L);
  const as = new Array(L + 1);
  as[0] = pixels;

  for (let l = 0; l < L; l++) {
    const fanIn = layerSizes[l];
    const fanOut = layerSizes[l + 1];
    const prev = as[l];
    const w = W[l];
    const b = B[l];
    const z = new Float32Array(fanOut);
    const a = new Float32Array(fanOut);

    for (let j = 0; j < fanOut; j++) {
      let sum = b[j];
      for (let i = 0; i < fanIn; i++) {
        const pv = prev[i];
        if (pv !== 0) sum += pv * w[i * fanOut + j];
      }
      z[j] = sum;
    }

    if (l < L - 1) {
      for (let j = 0; j < fanOut; j++) a[j] = act(z[j], cfg.activation);
    } else {
      let maxZ = z[0];
      for (let j = 1; j < fanOut; j++) if (z[j] > maxZ) maxZ = z[j];
      let sumE = 0;
      for (let j = 0; j < fanOut; j++) {
        const e = Math.exp(z[j] - maxZ);
        a[j] = e;
        sumE += e;
      }
      for (let j = 0; j < fanOut; j++) a[j] /= sumE;
    }

    zs[l] = z;
    as[l + 1] = a;
  }
  return { zs, as };
}

function evaluateSet(packed, labels, count) {
  const tmp = new Float32Array(784);
  let lossSum = 0;
  let correct = 0;
  for (let n = 0; n < count; n++) {
    decodeImage(packed, n, tmp);
    const y = labels[n];
    const { as } = forwardSingle(tmp);
    const probs = as[as.length - 1];
    const pTrue = Math.max(probs[y], 1e-7);
    lossSum -= Math.log(pTrue);
    let best = 0;
    for (let j = 1; j < 10; j++) if (probs[j] > probs[best]) best = j;
    if (best === y) correct++;
  }
  return { loss: lossSum / count, acc: correct / count };
}

function evaluateTest(count) {
  return evaluateSet(testPacked, testLabels, Math.min(count, nTest));
}

function evaluateTrainSample(count) {
  return evaluateSet(trainPacked, trainLabels, Math.min(count, nTrain));
}

function trainOneBatch() {
  const L = W.length;
  for (let l = 0; l < L; l++) {
    dW[l].fill(0);
    dB[l].fill(0);
  }

  const bs = cfg.batchSize;
  const tmp = new Float32Array(784);
  let batchLoss = 0;
  let batchCorrect = 0;
  let actualM = 0;
  let finishedEpoch = false;

  const deltas = new Array(L);
  for (let l = 0; l < L; l++) deltas[l] = new Float32Array(layerSizes[l + 1]);

  for (let m = 0; m < bs; m++) {
    if (cursor >= nTrain) {
      epoch++;
      cursor = 0;
      shuffleTrainOrder();
      finishedEpoch = true;
      if (stopAtEpochTarget !== null && epoch >= stopAtEpochTarget) {
        break;
      }
    }
    const idx = trainOrder[cursor++];
    decodeImage(trainPacked, idx, tmp);
    const y = trainLabels[idx];

    // Keep the last seen example in the batch for the live diagram
    currentExampleIdx = idx;
    currentExamplePixels.set(tmp);
    currentExampleLabel = y;

    const { zs, as } = forwardSingle(tmp);
    const probs = as[L];
    batchLoss -= Math.log(Math.max(probs[y], 1e-7));
    let best = 0;
    for (let j = 1; j < 10; j++) if (probs[j] > probs[best]) best = j;
    if (best === y) batchCorrect++;

    // Backward pass
    const outDelta = deltas[L - 1];
    for (let j = 0; j < 10; j++) outDelta[j] = probs[j] - (j === y ? 1.0 : 0.0);

    for (let l = L - 1; l >= 0; l--) {
      const fanIn = layerSizes[l];
      const fanOut = layerSizes[l + 1];
      const prevA = as[l];
      const delta = deltas[l];
      const dw = dW[l];
      const db = dB[l];

      for (let j = 0; j < fanOut; j++) db[j] += delta[j];
      for (let i = 0; i < fanIn; i++) {
        const ai = prevA[i];
        if (ai === 0) continue;
        const row = i * fanOut;
        for (let j = 0; j < fanOut; j++) dw[row + j] += ai * delta[j];
      }

      if (l > 0) {
        const prevDelta = deltas[l - 1];
        const prevZ = zs[l - 1];
        const w = W[l];
        for (let i = 0; i < fanIn; i++) {
          let sum = 0;
          const row = i * fanOut;
          for (let j = 0; j < fanOut; j++) sum += w[row + j] * delta[j];
          prevDelta[i] = sum * actDerivFromA(prevA[i], prevZ[i], cfg.activation);
        }
      }
    }

    actualM++;
    totalExamples++;
  }

  if (actualM > 0) {
    const scale = cfg.lr / actualM;
    for (let l = 0; l < L; l++) {
      const w = W[l];
      const b = B[l];
      const dw = dW[l];
      const db = dB[l];
      for (let k = 0; k < w.length; k++) w[k] -= scale * dw[k];
      for (let k = 0; k < b.length; k++) b[k] -= scale * db[k];
    }
    const curLoss = batchLoss / actualM;
    const curAcc = batchCorrect / actualM;
    lastTrainLoss = stepCount === 0 ? curLoss : 0.85 * lastTrainLoss + 0.15 * curLoss;
    lastTrainAcc = stepCount === 0 ? curAcc : 0.85 * lastTrainAcc + 0.15 * curAcc;
    stepCount++;
  }

  if (cursor >= nTrain) {
    epoch++;
    cursor = 0;
    shuffleTrainOrder();
    finishedEpoch = true;
  }

  return finishedEpoch;
}

function recordEval(fullTest = false) {
  const ev = evaluateTest(fullTest ? nTest : 400);
  lastTestLoss = ev.loss;
  lastTestAcc = ev.acc;
  const epochFloat = epoch + cursor / nTrain;
  history.push({
    x: epochFloat,
    trainLoss: lastTrainLoss,
    testLoss: lastTestLoss,
    trainAcc: lastTrainAcc,
    testAcc: lastTestAcc,
  });
  if (history.length > 200) {
    // Downsample gently while keeping endpoints
    const next = [];
    for (let i = 0; i < history.length; i += 2) next.push(history[i]);
    if (next[next.length - 1] !== history[history.length - 1]) {
      next.push(history[history.length - 1]);
    }
    history = next;
  }
}

function buildSnapshot() {
  const { zs, as } = forwardSingle(currentExamplePixels);
  return {
    type: "snapshot",
    cfg: { ...cfg },
    layerSizes: [...layerSizes],
    epoch,
    cursor,
    nTrain,
    nTest,
    totalExamples,
    stepCount,
    isPlaying,
    trainLoss: lastTrainLoss,
    trainAcc: lastTrainAcc,
    testLoss: lastTestLoss,
    testAcc: lastTestAcc,
    history,
    exampleLabel: currentExampleLabel,
    examplePixels: Array.from(currentExamplePixels),
    W: W.map((arr) => new Float32Array(arr)),
    B: B.map((arr) => new Float32Array(arr)),
    zs: zs.map((arr) => new Float32Array(arr)),
    as: as.map((arr) => new Float32Array(arr)),
  };
}

function computeBackprop(exampleIdx) {
  const idx =
    typeof exampleIdx === "number" && exampleIdx >= 0 && exampleIdx < nTrain
      ? exampleIdx
      : Math.floor(rand() * nTrain);
  const pixels = new Float32Array(784);
  decodeImage(trainPacked, idx, pixels);
  const y = trainLabels[idx];

  const { zs, as } = forwardSingle(pixels);
  const L = W.length;
  const probs = as[L];
  const loss = -Math.log(Math.max(probs[y], 1e-7));

  const deltas = new Array(L);
  const gradsW = new Array(L);
  const gradsB = new Array(L);

  const outDelta = new Float32Array(10);
  for (let j = 0; j < 10; j++) outDelta[j] = probs[j] - (j === y ? 1.0 : 0.0);
  deltas[L - 1] = outDelta;

  for (let l = L - 1; l >= 0; l--) {
    const fanIn = layerSizes[l];
    const fanOut = layerSizes[l + 1];
    const prevA = as[l];
    const delta = deltas[l];
    const gw = new Float32Array(fanIn * fanOut);
    const gb = new Float32Array(fanOut);
    for (let j = 0; j < fanOut; j++) gb[j] = delta[j];
    for (let i = 0; i < fanIn; i++) {
      const ai = prevA[i];
      if (ai === 0) continue;
      const row = i * fanOut;
      for (let j = 0; j < fanOut; j++) gw[row + j] = ai * delta[j];
    }
    gradsW[l] = gw;
    gradsB[l] = gb;

    if (l > 0) {
      const prevDelta = new Float32Array(fanIn);
      const prevZ = zs[l - 1];
      const w = W[l];
      for (let i = 0; i < fanIn; i++) {
        let sum = 0;
        const row = i * fanOut;
        for (let j = 0; j < fanOut; j++) sum += w[row + j] * delta[j];
        prevDelta[i] = sum * actDerivFromA(prevA[i], prevZ[i], cfg.activation);
      }
      deltas[l - 1] = prevDelta;
    }
  }

  // Pick 4 concrete sample weights across layers with non-zero gradients for Step 9
  const sampleUpdates = [];
  for (let l = L - 1; l >= 0 && sampleUpdates.length < 4; l--) {
    const fanIn = layerSizes[l];
    const fanOut = layerSizes[l + 1];
    const gw = gradsW[l];
    const w = W[l];
    let bestK = 0;
    let bestAbs = -1;
    for (let k = 0; k < gw.length; k++) {
      const ab = Math.abs(gw[k]);
      if (ab > bestAbs) {
        bestAbs = ab;
        bestK = k;
      }
    }
    const i = Math.floor(bestK / fanOut);
    const j = bestK % fanOut;
    const wOld = w[bestK];
    const grad = gw[bestK];
    const step = -cfg.lr * grad;
    const layerName =
      l === 0
        ? "Input→H1"
        : l === L - 1
          ? `H${l}→Out`
          : `H${l}→H${l + 1}`;
    sampleUpdates.push({
      label: `${layerName} [${i}→${j}]`,
      wOld,
      grad,
      deltaW: step,
      wNew: wOld + step,
    });
  }

  return {
    type: "backprop",
    exampleIdx: idx,
    label: y,
    pixels: Array.from(pixels),
    layerSizes: [...layerSizes],
    activation: cfg.activation,
    lr: cfg.lr,
    loss,
    zs: zs.map((a) => Array.from(a)),
    as: as.map((a) => Array.from(a)),
    deltas: deltas.map((a) => Array.from(a)),
    W: W.map((a) => new Float32Array(a)),
    sampleUpdates,
  };
}

function scheduleTick() {
  if (!isPlaying) return;
  const batchesPerTick =
    speed === "slow" ? 1 : speed === "medium" ? 8 : speed === "fast" ? 30 : 120;
  const delayMs =
    speed === "slow" ? 260 : speed === "medium" ? 50 : speed === "fast" ? 16 : 0;

  let finishedEpoch = false;
  for (let k = 0; k < batchesPerTick; k++) {
    const fin = trainOneBatch();
    if (fin) {
      finishedEpoch = true;
      if (stopAtEpochTarget !== null && epoch >= stopAtEpochTarget) {
        isPlaying = false;
        stopAtEpochTarget = null;
        break;
      }
    }
  }

  if (finishedEpoch) {
    recordEval(true);
  } else if (stepCount % 25 === 0) {
    recordEval(false);
  }

  postMessage(buildSnapshot());

  if (isPlaying) {
    loopTimer = setTimeout(scheduleTick, delayMs);
  }
}

async function loadDataset() {
  try {
    const resp = await fetch("data/mnist-30k.bin.gz");
    if (!resp.ok) throw new Error(`HTTP ${resp.status} loading MNIST dataset`);
    let buf;
    if (typeof DecompressionStream !== "undefined" && resp.body) {
      const ds = new DecompressionStream("gzip");
      const decompressed = resp.body.pipeThrough(ds);
      buf = await new Response(decompressed).arrayBuffer();
    } else {
      throw new Error("Browser lacks DecompressionStream('gzip')");
    }

    const view = new DataView(buf);
    const magic = view.getUint32(0, true);
    if (magic !== 0x4d4e5354) throw new Error("Invalid MNIST binary header");
    nTrain = view.getUint32(8, true);
    nTest = view.getUint32(12, true);

    const total = nTrain + nTest;
    const labelsOffset = 16;
    const imagesOffset = labelsOffset + total;

    trainLabels = new Uint8Array(buf, labelsOffset, nTrain);
    testLabels = new Uint8Array(buf, labelsOffset + nTrain, nTest);
    trainPacked = new Uint8Array(buf, imagesOffset, nTrain * 392);
    testPacked = new Uint8Array(buf, imagesOffset + nTrain * 392, nTest * 392);

    buildModel(true);
    postMessage({ type: "ready", nTrain, nTest });
    postMessage(buildSnapshot());
  } catch (err) {
    postMessage({ type: "error", message: err.message || String(err) });
  }
}

onmessage = (e) => {
  const msg = e.data || {};
  switch (msg.type) {
    case "init":
      loadDataset();
      break;

    case "reset":
      isPlaying = false;
      stopAtEpochTarget = null;
      if (loopTimer) clearTimeout(loopTimer);
      if (msg.cfg) cfg = { ...cfg, ...msg.cfg };
      buildModel(true);
      postMessage(buildSnapshot());
      break;

    case "setHyperparams":
      if (msg.lr !== undefined) cfg.lr = msg.lr;
      if (msg.batchSize !== undefined) cfg.batchSize = msg.batchSize;
      break;

    case "setSpeed":
      speed = msg.speed || "medium";
      break;

    case "play":
      if (!trainPacked) return;
      stopAtEpochTarget = null;
      if (!isPlaying) {
        isPlaying = true;
        scheduleTick();
      }
      break;

    case "pause":
      isPlaying = false;
      stopAtEpochTarget = null;
      if (loopTimer) clearTimeout(loopTimer);
      postMessage(buildSnapshot());
      break;

    case "step": {
      if (!trainPacked) return;
      isPlaying = false;
      stopAtEpochTarget = null;
      if (loopTimer) clearTimeout(loopTimer);
      const fin = trainOneBatch();
      recordEval(fin);
      postMessage(buildSnapshot());
      break;
    }

    case "trainEpoch":
      if (!trainPacked) return;
      if (loopTimer) clearTimeout(loopTimer);
      stopAtEpochTarget = epoch + 1;
      isPlaying = true;
      speed = msg.fast ? "max" : speed;
      scheduleTick();
      break;

    case "getBackprop":
      if (!trainPacked) return;
      postMessage(computeBackprop(msg.exampleIdx));
      break;

    case "predict": {
      if (!trainPacked) return;
      const px = new Float32Array(msg.pixels);
      const { as } = forwardSingle(px);
      const probs = Array.from(as[as.length - 1]);
      let pred = 0;
      for (let j = 1; j < 10; j++) if (probs[j] > probs[pred]) pred = j;
      postMessage({
        type: "prediction",
        requestId: msg.requestId,
        source: msg.source || "draw",
        trueLabel: msg.trueLabel ?? null,
        probs,
        pred,
      });
      break;
    }

    case "getTestGrid": {
      if (!testPacked) return;
      const count = msg.count || 30;
      const indices = msg.indices || [];
      if (indices.length === 0) {
        const used = new Set();
        while (indices.length < count && indices.length < nTest) {
          const idx = Math.floor(rand() * nTest);
          if (!used.has(idx)) {
            used.add(idx);
            indices.push(idx);
          }
        }
      }
      const tmp = new Float32Array(784);
      const items = indices.map((testIdx) => {
        decodeImage(testPacked, testIdx, tmp);
        const { as } = forwardSingle(tmp);
        const probs = Array.from(as[as.length - 1]);
        let pred = 0;
        for (let j = 1; j < 10; j++) if (probs[j] > probs[pred]) pred = j;
        return {
          testIdx,
          label: testLabels[testIdx],
          pred,
          conf: probs[pred],
          probs,
          pixels: Array.from(tmp),
        };
      });
      postMessage({ type: "testGrid", items });
      break;
    }
  }
};
