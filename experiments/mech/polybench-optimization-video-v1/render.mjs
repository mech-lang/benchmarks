import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { once } from 'node:events';
import fs from 'node:fs';
import { join, resolve, sep } from 'node:path';
import { finished } from 'node:stream/promises';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';

const { values, positionals } = parseArgs({
  options: { preview: { type: 'boolean' }, palette: { type: 'string', default: 'mech' } },
  allowPositionals: true,
});
assert(positionals.length <= 1, 'Usage: node render.mjs [--preview] [--palette mech|original] [output-directory]');
const { preview = false, palette: paletteName } = values;
const outputDirectory = resolve(positionals[0] ?? 'polybench-video-output');
const source = name => fileURLToPath(new URL(name, import.meta.url));
const data = JSON.parse(fs.readFileSync(source('data.json'), 'utf8'));
const finalEntryConfidence = JSON.parse(fs.readFileSync(source('final-entry-confidence.json'), 'utf8'));
data.finalEntryConfidence = finalEntryConfidence;
const finalCompiler = data.receipts.at(-1)[4];
assert.equal(finalEntryConfidence.compilerCommit, finalCompiler);
assert.equal(finalEntryConfidence.confidenceLevel, 0.95);
assert.equal(Object.keys(finalEntryConfidence.benchmarks).length, data.names.length);
const finalValues = data.events.at(-1)[9];
const finalRatios = new Map();
for (let field = 0; field < finalValues.length; field += 2) {
  const key = finalValues[field];
  const name = data.names[key];
  finalRatios.set(key, finalValues[field + 1]);
  const { estimate, lower, upper } = finalEntryConfidence.benchmarks[name];
  assert(Math.abs(estimate - finalValues[field + 1]) < 1e-8, 'Confidence estimate differs for ' + name);
  assert.equal(upper, data.entryUpperBounds[finalCompiler][key]);
  assert(0 < lower && lower <= estimate && estimate <= upper && upper < 1,
    'Expected a complete interval strictly below C parity for ' + name);
}
const palettes = JSON.parse(fs.readFileSync(source('palettes.json'), 'utf8'));
assert(Object.hasOwn(palettes, paletteName), 'Use --palette mech or --palette original');
const palette = palettes[paletteName];
const paletteCSS = Object.entries(palette).map(([role, color]) => `  --${role}: ${color};`).join('\n');
const partitionColors = [palette.blue, palette.orange].map(hex =>
  `rgb(${hex.slice(1).match(/../g).map(channel => Number.parseInt(channel, 16)).join(', ')})`);
const chromePath = process.env.CHROME_BIN ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
assert(fs.existsSync(chromePath), 'Install Google Chrome or set CHROME_BIN to its executable path');
assert(preview || process.platform === 'darwin', 'MP4 encoding uses AVFoundation on macOS');

function run(command, args) {
  const result = spawnSync(command, args, { stdio: 'inherit' });
  if (result.error) throw result.error;
  assert.equal(result.status, 0, `${command} failed (${result.signal ?? result.status})`);
}

async function stop(child) {
  if (!child?.pid || child.exitCode !== null || child.signalCode !== null) return;
  const exited = once(child, 'exit');
  child.kill();
  await exited;
}

fs.mkdirSync(outputDirectory, { recursive: true });
const directory = fs.mkdtempSync(join(outputDirectory, '.render-')) + sep;
let chrome;
let encoder;
try {
  const html = fs.readFileSync(source('frame.html'), 'utf8')
    .replace('<!-- PALETTE -->', () => `:root {\n${paletteCSS}\n}`)
    .replace('<!-- TIMING_DATA -->', () => JSON.stringify(data).replaceAll('<', '\\u003c'))
    .replace('<!-- ANIMATION_CODE -->', () => fs.readFileSync(source('animation.js'), 'utf8'));
  fs.writeFileSync(directory + 'preview-frame.html', html);
  if (!preview) {
    for (const tool of ['encode', 'inspect']) {
      run('xcrun', ['swiftc', '-O', '-module-cache-path', directory + 'swift-modules',
        source(tool + '.swift'), '-o', directory + tool]);
    }
  }
  chrome = spawn(chromePath, [
    '--headless=new', '--no-first-run', '--no-default-browser-check', '--disable-gpu',
    '--disable-background-networking', '--host-resolver-rules=MAP * ~NOTFOUND', '--remote-debugging-pipe',
    '--user-data-dir=' + directory + 'chrome-profile', 'about:blank'
  ], { stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'] });
  let log = '';
  chrome.stderr.on('data', (line) => { log += line.toString(); });
  const inflight = new Map();
  const contexts = new Map();
  const errors = [];
  let seq = 0;
  let buffer = '';
  chrome.stdio[4].on('data', (chunk) => {
    buffer += chunk.toString();
    let end;
    while ((end = buffer.indexOf('\0')) >= 0) {
      const event = JSON.parse(buffer.slice(0, end));
      buffer = buffer.slice(end + 1);
      if (event.method === 'Runtime.executionContextCreated') {
        const info = event.params.context;
        if (info.auxData?.isDefault) contexts.set(info.id, event.sessionId);
      }
      if (event.method === 'Runtime.exceptionThrown') errors.push(event.params.exceptionDetails);
      if (event.id !== undefined) {
        const complete = inflight.get(event.id);
        if (complete) {
          inflight.delete(event.id);
          if (event.error) complete.reject(new Error(event.error.message));
          else complete.resolve(event.result);
        }
      }
    }
  });
  let chromeFailure;
  function failChrome(error) {
    chromeFailure ??= error;
    for (const job of inflight.values()) job.reject(chromeFailure);
    inflight.clear();
  }
  chrome.on('error', failChrome);
  chrome.on('exit', (code, signal) => {
    failChrome(new Error(`Chrome exited ${signal ?? code}\n${log.slice(-2200)}`));
  });
  chrome.stdio[3].on('error', failChrome);
  function call(method, params = {}, sessionId) {
    if (chromeFailure) return Promise.reject(chromeFailure);
    const id = ++seq;
    return new Promise((resolve, reject) => {
      inflight.set(id, {resolve, reject});
      chrome.stdio[3].write(JSON.stringify({id, method, params, sessionId}) + '\0');
    });
  }
  function wait(ms) { return new Promise((resolve) => setTimeout(resolve, ms)); }
  const width = 1920;
  const height = 1080;
  const fps = 60;
  const atPlaybackRate = count => count * fps / 30;
  const events = data.events;
  assert.equal(data.names.length, 30);
  assert.equal(new Set(data.names).size, 30);
  assert.equal(events.length, data.receipts.length);
  for (const [index, event] of events.entries()) {
    assert(event[9].length === 60 && event[9].every((value, position) =>
      position % 2 === 0 || (Number.isFinite(value) && value > 0)),
    `Checkpoint ${index + 1} must have all 30 Mech/C ratios`);
  }
  assert.equal(new Set(data.receipts.map(row => row[4])).size,events.length);
  assert(data.receipts.every(row => row[5] === null));
  const last = events.length - 1;
  const markerFrames = data.milestones.map(([offset]) => events.findIndex(event => event[0] >= offset));
  const phaseAt = index => markerFrames.filter(start => start <= index).length;
  const decisions = new Set(data.decisionMilestones);
  const decisionFrames = data.decisionMilestones.map(phase => markerFrames[phase]);
  const fullSetStart = markerFrames[data.fullSetMilestone];
  assert.deepEqual(data.milestones.map(row => row[2]), ['Thin host', 'Sets swapped', 'Full Set']);
  assert.equal(data.decisionMilestones.length, 1);
  assert(decisionFrames.includes(fullSetStart));
  assert(events[fullSetStart-1][9].every((value, field) => field % 2 === 0 || value < 1));
  assert(events.slice(markerFrames[1], fullSetStart).every(event => event[5] === 1));
  const frames = events.map((_, i) => atPlaybackRate(i >= fullSetStart-1 && i < last ? 18 : 4));
  const ordinaryFrames = [...frames];
  const introFrames = 2 * fps;
  const captionLeadFrames = atPlaybackRate(3);
  const captionDrawFrames = atPlaybackRate(12);
  const captionAnimationFrames = captionLeadFrames + captionDrawFrames;
  const underlineFadeFrames = atPlaybackRate(8);
  const fadeUnderline = frame => 1 - Math.max(0, Math.min(frame / underlineFadeFrames, 1));
  const boundaryLead = captionAnimationFrames + atPlaybackRate(4);
  const zoomFrames = atPlaybackRate(24);
  const finalZoomHold = atPlaybackRate(8);
  const boundaryFrames = boundaryLead + zoomFrames + finalZoomHold;
  for (const boundary of markerFrames) {
    frames[boundary] += boundaryFrames;
  }
  const starts = [0, ...markerFrames.map((checkpoint, phase) => checkpoint - Number(decisions.has(phase)))];
  const work = data.workSeconds;
  const gaps = work.slice(1).flatMap((end,i) => end-work[i] > data.reportGapLimitSeconds ? [[work[i],end]] : []);
  const compact = seconds => Math.round((seconds-gaps.reduce((removed,[a,b]) => removed+Math.max(0,Math.min(seconds,b)-a),0))*1000)/1000;
  const plots = work.map((seconds,i)=>.59*compact(seconds)/compact(work.at(-1))+.41*i/(work.length-1));
  const markerPositions = markerFrames.map((i, phase) => {
    if (!decisions.has(phase)) return plots[i];
    const fraction = (data.milestoneWorkSeconds[phase] - work[i-1]) / (work[i] - work[i-1]);
    assert(fraction > 0 && fraction < 1);
    return plots[i-1] + fraction * (plots[i] - plots[i-1]);
  });
  const successCaptionFrames = captionAnimationFrames + atPlaybackRate(15);
  const dotStaggerFrames = atPlaybackRate(1);
  const dotPulseFrames = atPlaybackRate(3);
  const dotSequenceFrames = (data.names.length - 1) * dotStaggerFrames + dotPulseFrames;
  const finalDotHold = atPlaybackRate(24);
  const highlightFrames = dotSequenceFrames + finalDotHold;
  const finalDotOrder = [...finalRatios.keys()].sort((a, b) => finalRatios.get(b) - finalRatios.get(a) || a - b);
  const zoomOutFrames = atPlaybackRate(30);
  const overviewHold = atPlaybackRate(75);
  frames[last] = successCaptionFrames + highlightFrames + zoomOutFrames + overviewHold;
  const frameCount = frames.reduce((sum, next) => sum + next, introFrames);
  const beforeFrame = [introFrames];
  for (const count of frames) beforeFrame.push(beforeFrame.at(-1) + count);
  const pairedStart = data.receipts.findIndex(row => row[2] === 'Archived paired compiled entry');
  const longest = data.messages.map((message,i) => [message.length,i]).sort((a,b)=>b[0]-a[0]).slice(0,3).map(entry=>entry[1]);
  const reviewFrames = [...new Set([0, markerFrames[0]-1, markerFrames[0], pairedStart, pairedStart+24, markerFrames[1],
    Math.round((markerFrames[1] + fullSetStart) / 2), fullSetStart-1, fullSetStart,
    fullSetStart+1, last, ...longest])].sort((a,b)=>a-b);
  const highlightStart = beforeFrame[last] + successCaptionFrames;
  const zoomOutStart = highlightStart + highlightFrames;
  const captionStartFrames = [0, ...markerFrames.map(i => beforeFrame[i]), beforeFrame[last]];
  // The Full Set decision shows the previous result during its zoom.
  // The other milestones already show their checkpoint before the next one advances the sweep.
  const milestoneResumeFrames = markerFrames.map((i, marker) =>
    decisions.has(marker) ? beforeFrame[i] + boundaryFrames : beforeFrame[i + 1]);
  const underlineFadeStartFrames = [beforeFrame[1], ...milestoneResumeFrames];
  fs.writeFileSync(directory + 'timing.json', JSON.stringify({
    width, height, fps, frameCount, checkpoints: events.length, markerFrames,
    captionStartFrames, captionLeadFrames, captionDrawFrames, underlineFadeStartFrames, underlineFadeFrames,
    highlightStartSecond: highlightStart / fps,
    highlightReviewSecond: (zoomOutStart - 1) / fps,
    zoomOutStartSecond: zoomOutStart / fps,
    reviewFrames: [...reviewFrames, 1000+last, 2000+last, ...decisionFrames.map(i => 3000+i)],
    reviewSeconds: [
      ...reviewFrames.map(i => (beforeFrame[i] + Number(markerFrames.includes(i)) * boundaryFrames + 1) / fps),
      (zoomOutStart + Math.floor(zoomOutFrames/2) - 1) / fps,
      (zoomOutStart + zoomOutFrames + 1) / fps,
      ...decisionFrames.map(i => (beforeFrame[i] + boundaryLead + zoomFrames) / fps)
    ]
  }, null, 2));

  const {targetId} = await call('Target.createTarget', {url:'about:blank'});
  const {sessionId} = await call('Target.attachToTarget', {targetId, flatten:true});
  const step = (method, params = {}) => call(method, params, sessionId);
  await step('Emulation.setDeviceMetricsOverride', {width, height, deviceScaleFactor:1, mobile:false});
  await step('Runtime.enable');
  await step('Page.enable');
  await step('Page.navigate', {url:pathToFileURL(directory + 'preview-frame.html').href});
  let contextId;
  for (let i = 0; i < 40 && contextId == null; i++) {
    await wait(100);
    for (const [id, owner] of contexts) {
      if (owner !== sessionId) continue;
      try {
        const found = await step('Runtime.evaluate', {contextId:id, expression:'typeof window.renderVideoFrame', returnByValue:true});
        if (found.result.value === 'function') contextId = id;
      } catch {}
    }
  }
  assert(contextId, 'Video canvas failed to load');
  async function evaluate(expression) {
    const packet = await step('Runtime.evaluate', {contextId, expression, returnByValue:true});
    if (packet.exceptionDetails) throw new Error(packet.exceptionDetails.exception?.description || packet.exceptionDetails.text);
    return packet.result.value;
  }
  const format = new Intl.NumberFormat('en-US', { minimumFractionDigits:3, maximumFractionDigits:3 });
  let previous;
  let bottomAnchors;
  let legendAnchors;
  const startingMean = Math.exp(events[0][9].filter((_, field) => field % 2 === 1)
    .reduce((sum, ratio) => sum + Math.log(ratio), 0) / 30);
  const initial = new Set(data.original);
  const collator = new Intl.Collator('en-US', { numeric: true, sensitivity: 'base' });
  const phaseCaptions = [
    'We optimized the compiler on 15 benchmarks and held out 15 to test generalization.',
    'We switched to a thin host to measure compiled Mech code with less runtime overhead.',
    'Once the optimization set reached parity, we swapped the sets and optimized the holdout.',
    'With both sets at parity, we optimized all 30 to get each 95% confidence interval below 1×.',
  ];
  const successCaption = 'All 30 benchmarks achieve C parity, with 95% confidence intervals entirely below 1×.';
  async function capture(i, {highlight = null, ...options} = {}) {
    const {blend = 1, overview = false, milestone = false, captionProgress = null,
      underlineOpacity = 1, confidence = 0} = options;
    const args = JSON.stringify([i, options]);
    const state = await evaluate('window.renderVideoFrame(...' + args + ')');
    if (milestone) assert.equal(underlineOpacity, 1, 'Keep the underline solid through the milestone zoom');
    assert(Math.abs(state.underlineProgress - (captionProgress ?? 0)) < 1e-6, 'Incorrect caption underline length');
    assert(Math.abs(state.underlineOpacity - underlineOpacity) < 1e-6, 'Incorrect caption underline opacity');
    if (confidence) {
      assert.equal(i, last);
      assert.equal(state.confidence.rows.length, confidence);
      assert.equal(new Set(state.confidence.rows.map(row => row.key)).size, confidence);
      for (const row of state.confidence.rows) {
        assert(data.names[row.key], 'Invalid confidence row');
        assert(row.lower <= row.estimate && row.estimate <= row.upper && row.upper < state.confidence.parityX,
          'Confidence interval must be drawn below the parity line for ' + data.names[row.key]);
      }
    } else {
      assert.equal(state.confidence, null);
    }
    const marker = markerFrames.indexOf(i);
    const beforeBoundary = milestone && marker >= 0 && blend === 0;
    const decision = milestone && !beforeBoundary && decisions.has(marker);
    const snapshot = beforeBoundary || decision ? i - 1 : i;
    const phase = phaseAt(i);
    const from = !overview && blend < 1 ? phase - 1 : phase;
    const to = overview ? 0 : phase;
    const mix = blend * blend * (3 - 2 * blend);
    const cameraLeft = 1 - Math.exp((1-mix)*Math.log(1-plots[starts[from]]) + mix*Math.log(1-plots[starts[to]]));
    const top = data.zoomStages;
    const cameraTop = top[from].upper ** (1 - mix) * top[to].upper ** mix;
    assert.deepEqual([state.camera.from,state.camera.to],[from,to]);
    assert(Math.abs(state.camera.left - cameraLeft) < 1e-8);
    assert(Math.abs(state.camera.upper/cameraTop - 1) < 1e-8);
    const scan = decision ? markerPositions[marker] : plots[snapshot];
    const expectedX = state.plotLeft + (state.plotRight - state.plotLeft)*(scan-cameraLeft)/(1-cameraLeft);
    assert(Math.abs(state.x - expectedX) < 1e-6, 'Incorrect scan position during zoom');
    assert.deepEqual(state.count, [15,15]);
    assert.equal(state.cohortRow, false);
    const reversed = events[decision ? i : snapshot][5];
    const fullSet = decision || snapshot >= fullSetStart;
    const labels = ['Partition A', 'Partition B'].map((name, partition) =>
      name + ' (' + (fullSet || (partition ^ reversed) === 0 ? 'Optimization' : 'Holdout') + ')');
    assert.deepEqual(state.meanColumns, [0,1].map(partition =>
      format.format(events[snapshot][7 + (partition ^ events[snapshot][5])]) + '×'));
    assert.deepEqual(state.tableLabels, labels);
    assert.deepEqual(state.legendText, labels);
    assert(state.tableLabelsFit, 'Partition headings overflow at checkpoint ' + i);
    assert.deepEqual(state.tableColors, partitionColors);
    assert.deepEqual(state.legendColors, partitionColors);
    if (!legendAnchors) legendAnchors = state.legendAnchors;
    assert.deepEqual(state.legendAnchors, legendAnchors, 'Partition labels shifted');
    assert.deepEqual(state.phaseMarkers, markerFrames.map((frame, k) =>
      frame === i && (beforeBoundary || decision || !decisions.has(k))));
    assert.deepEqual(state.visiblePhases, markerPositions.flatMap((position, k) => position + 1e-9 >= cameraLeft ? [k] : []));
    assert.equal(state.phaseLabels.length, state.visiblePhases.length);
    for (const [mark, [x,y,width]] of state.phaseLabels.entries()) {
      for (const [left,top,otherWidth] of state.phaseLabels.slice(0,mark)) {
        assert(Math.abs(y-top) >= 22 || x >= left+otherWidth+9 || left >= x+width+9,
          'Adjacent boundary labels overlap');
      }
    }
    const values = events[snapshot][9].filter((_, field) => field % 2 === 1);
    const bounds = snapshot >= fullSetStart ? data.entryUpperBounds[data.receipts[snapshot][4]] : null;
    if (snapshot >= fullSetStart) assert.equal(bounds.length,30);
    const passingValues = bounds ?? values;
    const winCount = passingValues.filter(value => value < 1).length;
    assert.equal(state.wins, winCount + '/30');
    assert.equal(state.winsLabel,bounds ? 'Confirmed below 1× (95% CI)' : 'Benchmarks below 1×');
    assert.equal(state.fullSetLabel, 'Full Set Ratio:');
    assert.equal(state.fullSetLabelSize,25);
    assert.equal(state.filled, winCount);
    assert(state.segmentsDrawn, 'Progress notches are not visible at checkpoint ' + i);
    assert(state.numbersFit, 'A ratio overflows at checkpoint ' + i);
    assert.deepEqual(state.progress, [winCount,30]);
    const allMean = Math.pow(values.reduce((product, value) => product * value, 1), 1/30);
    assert.equal(state.overall, format.format(allMean) + '×');
    assert.equal(state.speedup, format.format(startingMean / allMean) + '×');
    assert.equal(state.speedupLabel, 'Speedup since start');
    assert(state.summaryFits, 'The Full Set Ratio or speedup overflows at checkpoint ' + i);
    const allNames = data.names.map((name,key) => ({name,key}))
      .sort((a,b) => collator.compare(a.name,b.name));
    const expectedOrder = [0, 1].map(partition => allNames
      .filter(({key}) => (initial.has(key) ? 0 : 1) === partition)
      .map(({key}) => key));
    assert.deepEqual(state.rows, expectedOrder);
    assert.deepEqual(state.displayed, expectedOrder.map(group => group.map(key => format.format(values[key]) + '×')));
    const passing = expectedOrder.flat().filter(key => passingValues[key] < 1);
    assert.deepEqual(state.checks, passing);
    assert.deepEqual(state.colored, passing);
    const sparkKeys = expectedOrder.flat();
    assert.equal(state.sparks.length, sparkKeys.length);
    for (const [row, spark] of state.sparks.entries()) {
      const partition = initial.has(sparkKeys[row]) ? 0 : 1;
      assert.equal(spark.checkpoint, snapshot);
      assert.equal(spark.partition, partition);
      assert.deepEqual(spark.strokes, [partitionColors[partition]]);
      assert.equal(spark.endpoint, partitionColors[partition]);
    }
    if (!bottomAnchors) bottomAnchors = state.bottom;
    assert.deepEqual(state.bottom, bottomAnchors, 'Bottom text shifted at checkpoint ' + i);
    const seconds = decision ? data.milestoneWorkSeconds[marker] : data.workSeconds[snapshot];
    const elapsed = new Intl.NumberFormat('en-US',{minimumFractionDigits:1,maximumFractionDigits:1}).format(seconds/3600);
    assert.equal(state.work, elapsed + 'h');
    assert(state.workX > state.x && state.workInsideChart, 'Elapsed time must stay inside the chart to the right of the sweep');
    assert.equal(state.workFontSize, 16);
    assert.equal(state.captionFontSize, 23);
    assert(state.captionAboveCheckpoint, 'Caption overlaps the checkpoint line');
    const caption = i === last ? successCaption : phaseCaptions[phase];
    assert.equal(state.caption, caption);
    assert.deepEqual(state.checkpoint, {
      ordinal: '#' + String(snapshot + 1).padStart(3, '0'),
      sha: data.receipts[snapshot][4].slice(0, 10),
      message: data.messages[snapshot]
    });
    assert(state.footerFits, 'Footer is clipped at checkpoint ' + i);
    if (blend === 1) {
      const labels = [Math.round(work[starts[to]]/3600), ...top[to].hours, Math.round(work.at(-1)/3600)].map(String);
      assert.equal(state.xTicks[0], labels[0]);
      assert.equal(state.xTicks.at(-1), labels.at(-1));
      assert(state.xTicks.length >= Math.min(3, labels.length));
      assert.deepEqual(state.xTicks, labels.filter(label => state.xTicks.includes(label)));
      assert(state.tickMarks.every(mark => mark.opacity >= .89));
      if (i === starts[to] && !decision) assert(Math.abs(state.x - state.plotLeft) < .01);
      if (to > 0) assert(state.yTicks.includes(top[to].upper + '×'));
      if (overview) {
        assert.equal(state.camera.left, 0);
        assert.deepEqual(state.visiblePhases, markerFrames.map((_,phase) => phase));
        assert(state.yTicks.includes('100k×'));
      }
    }
    assert.deepEqual(state.axesTitles, ['Mech / Clang-compiled C (log scale)','Elapsed time (hours worked)']);
    assert.deepEqual(state.tickMarks.map(mark => mark.x), state.tickLabelXs);
    assert(state.tickMarks.every(mark => mark.length === 8 && mark.width === 1.5));
    assert.deepEqual(state.scan, [state.x,48,3.8]);
    if (previous && i > previous.i && phase === previous.phase && blend === 1) {
      assert(state.x - previous.x >= 1, 'Horizontal progress stalled at checkpoint ' + i);
    }
    if (previous && i === previous.i) {
      if (overview) {
        assert(i === last && Math.abs(state.x - previous.x) < 1e-8);
        assert(state.camera.left < previous.cameraLeft && state.camera.upper > previous.cameraTop);
        assert.equal(state.wins, winCount + '/30');
        assert.equal(previous.captionProgress, 1, 'Complete the success underline before zooming out');
      } else if (previous.beforeBoundary && !beforeBoundary) {
        assert.equal(previous.captionProgress, 1, 'Complete the milestone underline before advancing');
      } else if (i === 0 && captionProgress === null && previous.captionProgress !== null) {
        assert.equal(previous.captionProgress, 1, 'Complete the opening underline before playback');
      } else if (decision !== previous.decision) {
        assert(!decision && state.x > previous.x, 'First new compiler result must follow the Full Set marker');
      } else if (blend > previous.blend) {
        assert(state.x < previous.x, 'The boundary should slide left as the zoom advances');
      }
    }
    if (highlight !== null) {
      assert.equal(i, last);
      assert(!overview && !confidence && blend === 1);
      assert.equal(captionProgress, 1, 'Keep the success caption visible during the dot cascade');
      if (highlight === 0) assert.equal(previous?.captionProgress, 1, 'Finish the underline before the first dot');
      const points = await evaluate('window.drawFinalBenchmarkDots(' +
        [highlight, dotStaggerFrames, dotPulseFrames].join(',') + ')');
      const count = Math.min(data.names.length, Math.floor(highlight / dotStaggerFrames) + 1);
      assert.deepEqual(points.map(point => point.key), finalDotOrder.slice(0, count));
      for (const [index, point] of points.entries()) {
        assert.equal(point.x, state.x, 'Final dots must remain on the last time coordinate');
        assert(Number.isFinite(point.y) && (index === 0 || point.y >= points[index - 1].y));
      }
    }
    previous = {
      i, phase, decision, beforeBoundary, captionProgress, blend, x: state.x,
      cameraLeft: state.camera.left, cameraTop: state.camera.upper
    };
    const {data: png} = await step('Page.captureScreenshot', {format:'png', captureBeyondViewport:false});
    return Buffer.from(png,'base64');
  }
  const captureHighlight = frame => capture(last, {captionProgress: 1, highlight: frame});
  const size = await evaluate(`(() => {
    const root = document.getElementById('polybench-video');
    const heading = root.querySelector('.pb-heading');
    const title = heading.querySelector('h1');
    const subtitle = heading.querySelector('.pv-subtitle');
    const headingBounds = heading.getBoundingClientRect();
    const mark = heading.querySelector('.pv-brand-mark').getBoundingClientRect();
    const environment = root.querySelector('.pv-environment');
    const footerBounds = environment.getBoundingClientRect();
    const checkpointBottom = root.querySelector('.pv-checkpoint').getBoundingClientRect().bottom;
    const headingFits = [title, subtitle].every(line => {
      const bounds = line.getBoundingClientRect();
      const lineHeight = parseFloat(getComputedStyle(line).lineHeight);
      return bounds.height <= lineHeight + 0.5 && bounds.bottom <= headingBounds.bottom + 0.5 &&
        bounds.right <= mark.left && line.scrollWidth <= line.clientWidth;
    });
    return { width:root.clientWidth, height:root.clientHeight,
      headingFits, title: title.textContent, subtitle: subtitle.textContent,
      brandFits: mark.width > 0 && mark.right <= headingBounds.right && mark.bottom <= headingBounds.bottom,
      environmentFits: environment.scrollWidth <= environment.clientWidth &&
        footerBounds.top >= checkpointBottom && footerBounds.bottom <= root.getBoundingClientRect().bottom,
      figure:root.querySelector('.pb-figure').clientHeight,
      panel:root.querySelector('.pv-snapshot').clientHeight,
      panels: [...root.querySelectorAll('[data-table]')].map(e => e.getBoundingClientRect().bottom)
    };
  })()`);
  assert.deepEqual([size.width,size.height], [width,height]);
  assert(size.headingFits && size.title.trim() && size.subtitle.trim(),
    'The title and subtitle must each fit on one line: ' + JSON.stringify(size));
  assert(size.brandFits, 'The Mech mark must fit inside the header');
  assert(size.environmentFits, 'Machine and toolchain details must fit below the checkpoint line');
  assert(size.figure >= 600 && size.panels.every(bottom=>bottom < height-45), JSON.stringify(size));
  if (preview) {
    fs.writeFileSync(directory + 'check-intro.png', await capture(0, {captionProgress: 0}));
    fs.writeFileSync(directory + 'check-intro-underline.png', await capture(0, {captionProgress: .5}));
    fs.writeFileSync(directory + 'check-intro-complete.png', await capture(0, {captionProgress: 1}));
    fs.writeFileSync(directory + 'check-intro-fade.png', await capture(2, {captionProgress: 1, underlineOpacity: .5}));
    for (const i of reviewFrames) {
      const marker = markerFrames.indexOf(i);
      if (marker >= 0) {
        fs.writeFileSync(directory + 'check-' + i + '-before.png', await capture(i, {
          milestone: true, blend: 0, captionProgress: 0
        }));
        fs.writeFileSync(directory + 'check-' + i + '-underlined.png', await capture(i, {
          milestone: true, blend: 0, captionProgress: 1
        }));
        fs.writeFileSync(directory + 'check-' + i + '-zoom.png', await capture(i, {
          milestone: true, blend: .5, captionProgress: 1
        }));
        const reviewName = decisions.has(marker) ? 'check-decision-' : 'check-pause-';
        fs.writeFileSync(directory + reviewName + i + '.png', await capture(i, {milestone: true, captionProgress: 1}));
      }
      fs.writeFileSync(directory + 'check-' + i + '.png', await capture(i));
    }
    fs.writeFileSync(directory + 'check-confidence.png', await capture(last, {confidence: data.names.length}));
    fs.writeFileSync(directory + 'check-final-caption-start.png', await capture(last, {captionProgress: 0}));
    fs.writeFileSync(directory + 'check-final-caption-underline.png', await capture(last, {captionProgress: .5}));
    fs.writeFileSync(directory + 'check-final-caption.png', await capture(last, {captionProgress: 1}));
    fs.writeFileSync(directory + 'check-dot-cascade-start.png', await captureHighlight(0));
    fs.writeFileSync(directory + 'check-dot-cascade.png', await captureHighlight(Math.floor(dotSequenceFrames / 2)));
    fs.writeFileSync(directory + 'check-final-dots.png', await captureHighlight(dotSequenceFrames));
    fs.writeFileSync(directory + 'check-overview-mid.png', await capture(last, {
      blend: .5, overview: true, captionProgress: 1
    }));
    fs.writeFileSync(directory + 'check-overview-end.png', await capture(last, {
      overview: true, captionProgress: 1
    }));
    console.log('Checked 30 ratios, tick placement, and the final overview.', reviewFrames, size);
  } else {
    const output = directory + 'polybench-optimization.mp4';
    encoder = spawn(directory+'encode', [width, height, fps, output].map(String), {stdio:['pipe','inherit','inherit']});
    const done = once(encoder, 'exit');
    encoder.stdin.on('error', error => { console.error('Video stream error:', error.message); });
    async function submit(png, count) {
      const header = Buffer.alloc(8);
      header.writeUInt32LE(png.length, 0);
      header.writeUInt32LE(count, 4);
      if (!encoder.stdin.write(Buffer.concat([header,png]))) {
        await Promise.race([once(encoder.stdin,'drain'), done.then(([code]) => { throw new Error('Encoder exited ' + code); })]);
      }
    }
    async function submitCaption(captureCaption, count) {
      const hold = count - captionAnimationFrames;
      assert(hold > 0, 'Allow time to read the underlined caption');
      await submit(await captureCaption(0), captionLeadFrames);
      for (let step = 1; step < captionDrawFrames; step++) {
        await submit(await captureCaption(step / captionDrawFrames), 1);
      }
      await submit(await captureCaption(1), hold + 1);
    }
    async function submitCheckpoint(i, firstFrame) {
      const count = ordinaryFrames[i];
      const offset = firstFrame - underlineFadeStartFrames[phaseAt(i)];
      const hold = Math.min(count, Math.max(0, -offset));
      const fadeEnd = Math.min(count, Math.max(0, underlineFadeFrames - offset));
      if (hold > 0) await submit(await capture(i, {captionProgress: 1}), hold);
      for (let frame = hold; frame < fadeEnd; frame++) {
        const underlineOpacity = fadeUnderline(offset + frame);
        await submit(await capture(i, {captionProgress: 1, underlineOpacity}), 1);
      }
      if (fadeEnd < count) await submit(await capture(i), count - fadeEnd);
    }
    await submitCaption(captionProgress => capture(0, {captionProgress}), introFrames);
    for (let i = 0; i < events.length; i++) {
      if (markerFrames.includes(i)) {
        await submitCaption(captionProgress => capture(i, {milestone: true, blend: 0, captionProgress}), boundaryLead);
        for (let n = 1; n <= zoomFrames; n++) {
          const hold = n === zoomFrames ? finalZoomHold : 0;
          await submit(await capture(i, {
            milestone: true, blend: n / zoomFrames, captionProgress: 1
          }), 1 + hold);
        }
        await submitCheckpoint(i, beforeFrame[i] + boundaryFrames);
      } else if (i === last) {
        await submitCaption(captionProgress => capture(i, {captionProgress}), successCaptionFrames);
        for (let frame = 0; frame < dotSequenceFrames; frame++) {
          await submit(await captureHighlight(frame), 1);
        }
        await submit(await captureHighlight(dotSequenceFrames), finalDotHold);
        for (let n = 1; n <= zoomOutFrames; n++) {
          const hold = n === zoomOutFrames ? overviewHold : 0;
          await submit(await capture(i, {
            blend: n / zoomOutFrames, overview: true, captionProgress: 1
          }), 1 + hold);
        }
      } else {
        await submitCheckpoint(i, beforeFrame[i]);
      }
      if ((i + 1) % 50 === 0 || i === last) console.log('Rendered ' + (i + 1) + '/' + events.length + ' checkpoints.');
    }
    encoder.stdin.end();
    await finished(encoder.stdin);
    const [code] = await done;
    assert.equal(code,0);

    run(directory + 'inspect', [directory]);
    console.log('Complete', events.length, 'checkpoints in', frameCount / fps, 'seconds.');
  }
  assert.deepEqual(errors, []);
  for (const name of fs.readdirSync(directory)) {
    if (name === 'timing.json' || name === 'polybench-optimization.mp4' ||
        /^(check|decoded)-.*\.png$/.test(name)) {
      fs.renameSync(directory + name, join(outputDirectory, name));
    }
  }
  console.log('Output directory:', outputDirectory);
} finally {
  await Promise.all([stop(chrome), stop(encoder)]);
  fs.rmSync(directory, { recursive: true, force: true, maxRetries: 3 });
}
