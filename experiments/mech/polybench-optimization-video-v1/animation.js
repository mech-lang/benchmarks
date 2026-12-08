(() => {
  const root = document.getElementById('polybench-video');
  const data = JSON.parse(document.getElementById('polybench-video-data').textContent);
  const query = (selector) => root.querySelector(selector);
  const canvas = query('canvas');
  const context = canvas.getContext('2d');
  const axes = query('.pb-axes');
  const figure = query('.pb-figure');
  const slider = query('[data-position]');
  const play = query('[data-play]');
  const selector = query('[data-benchmark]');
  const roleLabels = [...root.querySelectorAll('[data-role-name]')];
  const when = query('[data-time]');
  const label = query('[data-label]');
  const ordinal = query('[data-ordinal]');
  const workValue = query('[data-work-value]');
  const selectedValue = query('[data-selected]');
  const evidence = query('[data-source]');
  const announcement = query('[data-live]');
  const events = data.events;
  const fullSetRatios = events.map(event => {
    const values = event[9];
    let logTotal = 0;
    for (let i = 1; i < values.length; i += 2) logTotal += Math.log(values[i]);
    return Math.exp(logTotal / data.names.length);
  });
  const east = { timeZone: 'America/New_York' };
  const groupTables = [...root.querySelectorAll('[data-table]')];
  const tableHeadings = [...root.querySelectorAll('.pv-set-heading')];
  const legendItems = [...root.querySelectorAll('.pb-key')];
  const setMeans = [...root.querySelectorAll('[data-set-mean]')];
  const overallReadout = query('[data-overall]');
  const speedupReadout = query('[data-speedup]');
  const parityProgress = query('[data-parity-progress]');
  const parityNotches = Array.from({length: data.names.length}, () => {
    const notch = document.createElement('span');
    notch.setAttribute('aria-hidden', 'true');
    parityProgress.append(notch);
    return notch;
  });
  const winsReadout = query('[data-wins]');
  const winsLabel = query('[data-wins-label]');
  const shaReadout = query('[data-sha]');
  const alphabetic = new Intl.Collator('en-US', { numeric: true, sensitivity: 'base' });
  const dateTime = new Intl.DateTimeFormat('en-US', {
    ...east, month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZoneName: 'short'
  });
  const roleNames = ['Optimization', 'Holdout'];
  const legendNames = roleNames.map(role => role + ' set');
  const sourceBase = (revision) => 'https://github.com/mech-lang/mech/blob/' + revision + '/' + data.sourceRoot + '/';
  const named = {
    'atax': 'ATAX', 'bicg': 'BiCG', 'fdtd-2d': 'FDTD 2D', 'gemm': 'GEMM', 'gemver': 'GEMVER',
    'gesummv': 'GESUMMV', 'gramschmidt': 'Gram–Schmidt', 'heat-3d': 'Heat 3D',
    'jacobi-1d': 'Jacobi 1D', 'jacobi-2d': 'Jacobi 2D', 'lu': 'LU', 'ludcmp': 'LUDCMP',
    'mvt': 'MVT', 'seidel-2d': 'Seidel 2D', 'symm': 'SYMM', 'syr2k': 'SYR2K',
    'syrk': 'SYRK', 'trisolv': 'TRISOLV', 'trmm': 'TRMM'
  };
  const titleFor = (name) => named[name] || name.charAt(0).toUpperCase() + name.slice(1);
  const absolute = (t) => new Date((data.begin + t) * 1000);
  const ratios = new Intl.NumberFormat('en-US', { minimumFractionDigits: 3, maximumFractionDigits: 3 });
  const workedHours = new Intl.NumberFormat('en-US', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const display = (v) => v == null ? '—' : ratios.format(v) + '×';
  const initialOptimization = new Set(data.original);
  const cohortOf = (id) => initialOptimization.has(id) ? 0 : 1;
  const stableKinds = new Set(data.kinds);
  const work = data.workSeconds;
  const maximumTime = work[work.length - 1];
  const gaps = work.slice(1).flatMap((end, i) => end - work[i] > data.reportGapLimitSeconds ? [[work[i], end]] : []);
  // Compress only the drawing and playback clocks. Labels report the actual logged hours.
  const plotTime = (seconds) => {
    let plotted = seconds;
    for (const [start, end] of gaps) {
      if (seconds <= start) break;
      plotted -= Math.min(seconds, end) - start;
    }
    return Math.round(plotted * 1000) / 1000;
  };
  const compactWork = work.map(plotTime);
  const minimumSpacingShare = .41;
  const plotted = compactWork.map((seconds, i) =>
    (1 - minimumSpacingShare) * seconds / compactWork.at(-1) + minimumSpacingShare * i / (events.length - 1));
  const maximumPlottedTime = plotted[plotted.length - 1];
  function plotAt(seconds) {
    const after = lowerBound(work, seconds, value => value);
    if (work[after] === seconds) return plotted[after];
    const before = after - 1;
    const fraction = (seconds - work[before]) / (work[after] - work[before]);
    return plotted[before] + fraction * (plotted[after] - plotted[before]);
  }
  const boundaryCheckpoints = data.milestones.map(([offset]) => lowerBound(events, offset, event => event[0]));
  const boundaries = boundaryCheckpoints.map((checkpoint, index) => {
    const decision = data.decisionMilestones.includes(index);
    const seconds = decision ? data.milestoneWorkSeconds[index] : work[checkpoint];
    return {
      checkpoint, decision, seconds, position: plotAt(seconds),
      snapshot: decision ? checkpoint - 1 : checkpoint,
      split: events[checkpoint][5]
    };
  });
  const boundaryAt = new Map(boundaries.map(boundary => [boundary.checkpoint, boundary]));
  const fullSetBoundary = boundaries[data.fullSetMilestone];
  const isFullSet = (index, decision = null) => index >= fullSetBoundary.checkpoint || decision === fullSetBoundary;
  const plottedRole = (cohort, index) => isFullSet(index) ? 0 : cohort ^ events[index][5];
  const roleChanges = events.flatMap((event, index) => {
    if (index === 0 || (event[5] === events[index - 1][5] && index !== fullSetBoundary.checkpoint)) return [];
    return [{ index, position: boundaryAt.get(index)?.position ?? plotted[index] }];
  });
  let boundaryMarkers = [];
  let sweepHead;
  const phaseStarts = [0, ...boundaries.map(boundary => boundary.snapshot)];
  const cameras = data.zoomStages.map((stage, phase) => {
    const start = phaseStarts[phase];
    const xTicks = [
      { position: plotted[start], hour: Math.round(work[start] / 3600) },
      ...stage.hours.map(hour => ({ position: plotAt(hour * 3600), hour })),
      { position: maximumPlottedTime, hour: Math.round(maximumTime / 3600) }
    ];
    return { left: plotted[start], logTop: Math.log10(stage.upper), xTicks, yTicks: stage.ratios };
  });
  let view = { from: 0, to: 0, progress: 1, left: 0, logTop: cameras[0].logTop };

  function setCamera(index, progress, overview) {
    const phase = boundaryCheckpoints.reduce((count, boundary) => count + Number(index >= boundary), 0);
    const from = !overview && progress < 1 && boundaryCheckpoints[phase - 1] === index ? phase - 1 : phase;
    const to = overview ? 0 : phase;
    const eased = progress * progress * (3 - 2 * progress);
    if (view.from === from && view.to === to && view.progress === eased) return;
    view = {
      from, to, progress: eased,
      left: maximumPlottedTime
        - ((maximumPlottedTime - cameras[from].left) ** (1 - eased)
           * (maximumPlottedTime - cameras[to].left) ** eased),
      logTop: cameras[from].logTop + eased * (cameras[to].logTop - cameras[from].logTop)
    };
    layout(false);
  }

  function tickMix(before, after, key) {
    const ticks = new Map(before.map(tick => [key(tick), { tick, opacity: 1 - view.progress }]));
    for (const tick of after) {
      const id = key(tick);
      ticks.set(id, { tick, opacity: ticks.has(id) ? 1 : view.progress });
    }
    return [...ticks.values()].filter(entry => entry.opacity > .01);
  }
  const hoursNumber = new Intl.NumberFormat('en-US', { maximumFractionDigits: 1 });
  const hours = (seconds) => hoursNumber.format(seconds / 3600) + ' h';
  const pace = plotted.map((seconds, i) => .56 * seconds / maximumPlottedTime + .44 * i / (events.length - 1));
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let frame = 0;
  let decisionFrame = null;
  let benchmark = -1;
  let geometry;
  let coordinates = [];
  let colors = [];
  let foreground;
  let queued = 0;
  let playedAt = 0;
  let elapsedStart = 0;
  let currentPeek = -1;

  slider.max = String(events.length - 1);
  query('[data-total]').textContent = '· ' + events.length.toLocaleString('en-US') + ' results';
  for (const [index, name] of data.names.entries()) {
    const option = document.createElement('option');
    option.value = String(index);
    option.textContent = titleFor(name);
    selector.append(option);
  }

  function lowerBound(items, value, key, size = items.length) {
    let left = 0;
    let right = size;
    while (left < right) {
      const middle = (left + right) >>> 1;
      if (key(items[middle]) < value) left = middle + 1;
      else right = middle;
    }
    return left;
  }

  for (const [i, [offset, , name, detail]] of data.milestones.entries()) {
    const button = document.createElement('button');
    button.className = 'btn btn-ghost';
    button.type = 'button';
    button.textContent = name + ' · ' + hours(data.milestoneWorkSeconds[i]);
    button.dataset.tooltip = detail;
    button.addEventListener('click', () => {
      stop();
      seek(Math.min(events.length - 1, lowerBound(events, offset, (e) => e[0])), true);
    });
    query('.pb-events').append(button);
  }

  const svgNS = 'http://www.w3.org/2000/svg';
  function svg(name, config, text) {
    const element = document.createElementNS(svgNS, name);
    for (const [key, value] of Object.entries(config)) element.setAttribute(key, value);
    if (text !== undefined) element.textContent = text;
    axes.append(element);
    return element;
  }

  function activeBoundary(index, decision) {
    const boundary = boundaryAt.get(index);
    return decision ?? (boundary && !boundary.decision ? boundary : null);
  }

  function highlightBoundary(index, decision = null) {
    const active = activeBoundary(index, decision);
    for (const [i, marker] of boundaryMarkers.entries()) {
      marker.classList.toggle('is-active', boundaries[i] === active);
    }
  }

  function layout(paint = true) {
    const width = Math.round(figure.clientWidth);
    const height = Math.round(figure.clientHeight);
    if (width < 200 || height < 200) return;
    const pixel = window.devicePixelRatio || 1;
    canvas.width = Math.round(width * pixel);
    canvas.height = Math.round(height * pixel);
    context.setTransform(pixel, 0, 0, pixel, 0, 0);
    const left = 108;
    const right = width - 14;
    const top = 48;
    const bottom = height - 65;
    const lower = Math.log10(data.domain[0]);
    const upper = view.logTop;
    const x = (offset) => left + (right - left) * (offset - view.left) / (maximumPlottedTime - view.left);
    const y = (value) => bottom - (bottom - top) * (Math.log10(value) - lower) / (upper - lower);
    geometry = { width, height, left, right, top, bottom, x, y };
    axes.setAttribute('viewBox', '0 0 ' + width + ' ' + height);
    axes.replaceChildren();
    const axisWord = { class: 'text-small' };
    const grid = { stroke: 'var(--border)', 'stroke-width': 1 };
    const line = (x1, y1, x2, y2, styling = {}) => svg('line', { x1, y1, x2, y2, ...grid, ...styling });
    const text = (word, xp, yp, anchor = 'start', extra = {}) => svg('text', {
      x: xp, y: yp, 'text-anchor': anchor, ...axisWord, ...extra
    }, word);

    const middleY = (top + bottom) / 2;
    text('Mech/C (log scale)', 18, middleY, 'middle', {
      class: 'text-small pv-y-title',
      transform: 'rotate(-90 18 ' + middleY + ')',
    });
    const before = cameras[view.from];
    const after = cameras[view.to];
    for (const {tick: value, opacity} of tickMix(before.yTicks, after.yTicks, value => value)) {
      const yp = y(value);
      if (yp < top - .01 || yp > bottom + .01) continue;
      const parity = value === 1;
      const color = parity ? { stroke: 'var(--muted-foreground)', 'stroke-dasharray': '5 4' } : {};
      line(left, yp, right, yp, { ...color, opacity });
      const tick = value >= 1000 ? value / 1000 + 'k×' : value + '×';
      text(tick, left - 7, yp + 4, 'end', { class: parity ? 'text-small pb-parity-text pv-y-tick' : 'text-small pv-y-tick', opacity });
      if (parity && width >= 454) {
        let labelX = left + 8;
        const note = text('C parity', labelX, yp - 6, 'start', { class: 'text-small pb-parity-text', opacity });
        const labelWidth = note.getComputedTextLength();
        for (const boundary of boundaries) {
          const boundaryX = x(boundary.position);
          if (boundaryX >= labelX - 4 && boundaryX <= labelX + labelWidth + 4) labelX = boundaryX + 8;
        }
        note.setAttribute('x', labelX);
      }
    }
    line(left, top, left, bottom);
    line(left, bottom, right, bottom);

    const xTicks = tickMix(before.xTicks, after.xTicks, tick => tick.hour);
    xTicks.sort((a,b) => b.opacity - a.opacity || a.tick.position - b.tick.position);
    const tickBounds = [];
    for (const {tick: {position, hour}, opacity} of xTicks) {
      const xp = x(position);
      if (xp < left - .01 || xp > right + .01) continue;
      const anchor = xp < left + 17 ? 'start' : xp > right - 17 ? 'end' : 'middle';
      const label = text(String(hour), xp, bottom + 27, anchor, { class: 'text-small pv-x-tick', opacity });
      const {x: start, width} = label.getBBox();
      const end = start + width;
      if (tickBounds.some(([otherStart, otherEnd]) => end + 6 > otherStart && otherEnd + 6 > start)) {
        label.remove();
        continue;
      }
      tickBounds.push([start,end]);
      line(xp, bottom, xp, bottom + 8, {
        class: 'pv-x-mark', stroke: 'var(--muted-foreground)', 'stroke-width': 1.5, opacity: .90 * opacity
      });
    }
    text('Elapsed time (hours worked)', (left + right) / 2, height - 9, 'middle',
         { class: 'text-small pv-x-title' });

    const markerLanes = [[], []];
    boundaryMarkers = data.milestones.map(([, , name], i) => {
      const xp = x(boundaries[i].position);
      const marker = svg('g', { class: 'pv-boundary', 'data-boundary-marker': i });
      const divider = line(xp, top, xp, bottom, { class: 'pv-boundary-rule', 'stroke-dasharray': '3 4' });
      const dot = svg('circle', { cx: xp, cy: top, r: 2.5, class: 'pv-boundary-dot' });
      const caption = text(name, xp, top - 13, 'middle', { class: 'text-small pv-boundary-label' });
      marker.append(divider, dot, caption);
      const half = caption.getComputedTextLength() / 2;
      const center = Math.min(right - half, Math.max(left + half, xp));
      caption.setAttribute('x', center);
      if (xp < left - .01 || xp > right + .01) {
        marker.setAttribute('display','none');
      } else {
        const extent = [center - half, center + half];
        const lane = markerLanes[0].some(([a,b]) => extent[0] < b + 12 && extent[1] > a - 12) ? 1 : 0;
        markerLanes[lane].push(extent);
        caption.setAttribute('y', top - 13 - 23 * lane);
      }
      return marker;
    });
    highlightBoundary(frame, decisionFrame);
    sweepHead = svg('circle', { class: 'pv-sweep-head', cy: top, r: 3.8, fill: 'var(--foreground)' });

    const tokens = getComputedStyle(root);
    function resolve(value) {
      const swatch = document.createElement('span');
      swatch.style.color = value;
      root.append(swatch);
      const color = getComputedStyle(swatch).color;
      swatch.remove();
      return color;
    }
    colors = [resolve('var(--pb-opt)'), resolve('var(--pb-hold)')];
    foreground = tokens.color;
    coordinates = events.map((e, i) => {
      const marks = [];
      for (let field = 0; field < e[9].length; field += 2) {
        const key = e[9][field];
        marks.push([key, cohortOf(key), y(e[9][field + 1])]);
      }
      const average = e[5] ? [e[8], e[7]] : [e[7], e[8]];
      return {
        index: i, x: x(plotted[i]), marks, average: average.map((v) => v == null ? null : y(v)),
        fullSet: y(fullSetRatios[i]), era: e[4], major: stableKinds.has(data.kinds[e[6]])
      };
    });
    if (paint) draw(frame, currentPeek < 0 ? frame : currentPeek, decisionFrame);
  }

  function dot(px, py, radius) {
    context.moveTo(px + radius, py);
    context.arc(px, py, radius, 0, 2 * Math.PI);
  }

  function addSegment(path, startX, startY, endX, endY) {
    if (startX >= endX) return;
    path.moveTo(startX, startY);
    path.lineTo(endX, endY);
  }

  function connect(paths, previous, row, y, cohort) {
    if (!previous || previous.row.x >= row.x) return;
    const from = previous.row;
    let startX = from.x;
    let startY = previous.y;
    let role = plottedRole(cohort, from.index);
    // Keep each cohort's line continuous and change its color at the recorded boundary.
    for (const change of roleChanges) {
      if (change.index <= from.index) continue;
      if (change.index > row.index) break;
      const boundaryX = geometry.x(change.position);
      const fraction = (boundaryX - from.x) / (row.x - from.x);
      const boundaryY = previous.y + (y - previous.y) * fraction;
      addSegment(paths[role], startX, startY, boundaryX, boundaryY);
      startX = boundaryX;
      startY = boundaryY;
      role = plottedRole(cohort, change.index);
    }
    addSegment(paths[role], startX, startY, row.x, y);
  }

  function draw(index, inspected = index, decision = null) {
    if (!geometry) return;
    const { width, height, left, right, top, bottom } = geometry;
    context.clearRect(0, 0, width, height);
    context.save();
    context.beginPath();
    context.rect(left, top, right - left + 2, bottom - top + 1);
    context.clip();
    context.lineJoin = 'round';
    context.lineCap = 'round';
    context.setLineDash([]);

    for (let era = 0; era < 2; era++) {
      const individualPaths = [new Path2D(), new Path2D()];
      const averagePaths = [new Path2D(), new Path2D()];
      const lastMark = new Array(data.names.length);
      const lastAverage = [null, null];
      for (let i = 0; i <= index; i++) {
        const row = coordinates[i];
        if (row.era !== era || !row.major) continue;
        for (const [key, cohort, y] of row.marks) {
          if (row.average[cohort] === null || (benchmark >= 0 && benchmark !== key)) continue;
          connect(individualPaths, lastMark[key], row, y, cohort);
          lastMark[key] = { row, y };
        }
        if (!isFullSet(i)) {
          for (let cohort = 0; cohort < 2; cohort++) {
            const y = row.average[cohort];
            if (y === null) continue;
            connect(averagePaths, lastAverage[cohort], row, y, cohort);
            lastAverage[cohort] = { row, y };
          }
        }
      }
      for (let role = 0; role < 2; role++) {
        context.strokeStyle = colors[role];
        context.fillStyle = colors[role];
        context.lineWidth = benchmark < 0 ? 1.11 : 1.8;
        context.globalAlpha = benchmark < 0 ? .37 : .90;
        context.stroke(individualPaths[role]);

        for (const focused of benchmark < 0 ? [true] : [false, true]) {
          context.globalAlpha = benchmark < 0 ? .32 : focused ? .95 : .12;
          context.beginPath();
          for (let i = 0; i <= index; i++) {
            const row = coordinates[i];
            if (row.era !== era) continue;
            for (const [key, cohort, y] of row.marks) {
              if (plottedRole(cohort, i) !== role || (benchmark >= 0 && (key === benchmark) !== focused)) continue;
              dot(row.x, y, benchmark >= 0 && focused ? 2.25 : 1.12);
            }
          }
          context.fill();
        }

        context.globalAlpha = .96;
        context.lineWidth = 3.2;
        context.stroke(averagePaths[role]);
        context.globalAlpha = .72;
        context.beginPath();
        for (let i = 0; i <= index; i++) {
          const row = coordinates[i];
          const y = row.average[role ^ events[i][5]];
          if (!isFullSet(i) && row.era === era && y !== null) {
            dot(row.x, y, row.major ? 2.3 : 1.7);
          }
        }
        context.fill();
      }
    }
    if (isFullSet(index, decision)) {
      const seed = coordinates[fullSetBoundary.snapshot];
      context.setLineDash([]);
      context.strokeStyle = colors[0];
      context.globalAlpha = .96;
      context.lineWidth = 3.2;
      context.beginPath();
      context.moveTo(geometry.x(fullSetBoundary.position), seed.fullSet);
      for (let i = fullSetBoundary.checkpoint; i <= index; i++) {
        const row = coordinates[i];
        context.lineTo(row.x, row.fullSet);
      }
      context.stroke();
    }
    context.globalAlpha = .42;
    context.strokeStyle = foreground;
    context.lineWidth = 1;
    context.setLineDash([3, 4]);
    const current = coordinates[inspected];
    const scanX = decision ? geometry.x(decision.position) : current.x;
    sweepHead.setAttribute('cx', scanX);
    sweepHead.setAttribute('fill', activeBoundary(inspected, decision) ? 'var(--active-boundary)' : 'var(--foreground)');
    context.beginPath();
    context.moveTo(scanX, top);
    context.lineTo(scanX, bottom);
    context.stroke();
    context.setLineDash([]);
    context.globalAlpha = 1;
    const activeMeans = isFullSet(inspected, decision)
      ? [[0, current.fullSet]]
      : current.average.map((y, cohort) => [plottedRole(cohort, inspected), y]);
    for (const [role, y] of activeMeans) {
      if (y === null) continue;
      context.fillStyle = colors[role];
      context.beginPath();
      dot(isFullSet(inspected, decision) ? scanX : current.x, y, 4);
      context.fill();
    }
    // A triangle marks a sampled benchmark that is above the current zoom window.
    const above = Array.from(new Set(current.marks.filter(([, , y]) => y < top - .01)
      .map(([, cohort]) => isFullSet(inspected, decision) ? 0 : plottedRole(cohort, inspected))));
    for (const [i, role] of above.entries()) {
      const baseX = Math.max(left + 6, Math.min(right - 6 - 11 * (above.length - 1), current.x - 5 * (above.length - 1)));
      const px = baseX + 11 * i;
      context.fillStyle = colors[role];
      context.beginPath();
      context.moveTo(px, top + 7);
      context.lineTo(px - 3.8, top + 14);
      context.lineTo(px + 3.8, top + 14);
      context.closePath();
      context.fill();
    }
    if (benchmark >= 0) {
      const picked = current.marks.find(([key]) => key === benchmark);
      if (picked) {
        context.fillStyle = colors[plottedRole(picked[1], inspected)];
        context.beginPath();
        dot(current.x, picked[2], 4);
        context.fill();
      }
    }
    context.restore();
  }

  const sparkWidth = 76;
  const sparkHeight = 26;
  const sparkX = position => 2 + (sparkWidth - 4) * position;
  const sparkRoleStarts = [0, 1].map(cohort => {
    const runs = [{ index: 0, x: 0, role: plottedRole(cohort, 0) }];
    for (const { index, position } of roleChanges) {
      if (index >= fullSetBoundary.checkpoint) break;
      const role = plottedRole(cohort, index);
      if (role !== runs.at(-1).role) runs.push({ index, x: sparkX(position), role });
    }
    return runs;
  });
  const sparkSamples = Array.from({length: data.names.length}, () => []);
  for (const event of events) {
    for (let i = 0; i < event[9].length; i += 2) {
      sparkSamples[event[9][i]].push(Math.log(event[9][i + 1]));
    }
  }
  const sparkSeries = sparkSamples.map(samples => {
    const low = Math.min(0, ...samples);
    const high = Math.max(0, ...samples);
    const y = value => (sparkHeight - 2 - (sparkHeight - 4) * (value - low) / (high - low || 1)).toFixed(2);
    const points = samples.map((value, i) => ({ x: sparkX(plotted[i]).toFixed(2), y: y(value) }));
    const commands = points.map(({ x, y }, i) => {
      const startsRun = i === 0 || events[i - 1][4] !== events[i][4];
      return (startsRun ? 'M' : 'L') + x + ',' + y;
    });
    return { parity: y(0), points, commands };
  });

  function sparkline(key, index, fullSet) {
    const series = sparkSeries[key];
    const cohort = cohortOf(key);
    const spark = document.createElementNS(svgNS, 'svg');
    spark.setAttribute('class', 'pv-spark');
    spark.setAttribute('viewBox', '0 0 ' + sparkWidth + ' ' + sparkHeight);
    spark.setAttribute('role', 'img');
    spark.setAttribute('aria-label', 'Mech/C history on a fixed log scale');
    spark.dataset.checkpoint = index;
    const add = (tag, attributes, parent = spark) => {
      const node = document.createElementNS(svgNS, tag);
      for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
      parent.append(node);
      return node;
    };
    add('line', { x1: 2, x2: sparkWidth - 2, y1: series.parity, y2: series.parity, class: 'pv-spark-guide' });

    // Split phases show historical roles. The unified table uses its single active set color.
    const definitions = add('defs', {});
    const pathId = 'pv-spark-path-' + key;
    add('path', { id: pathId, d: series.commands.slice(0, index + 1).join('') }, definitions);
    const runs = fullSet ? [{ x: 0, role: 0 }]
      : sparkRoleStarts[cohort].filter(run => run.index <= index);
    for (const [i, run] of runs.entries()) {
      const clipId = pathId + '-clip-' + i;
      const endX = runs[i + 1]?.x ?? sparkWidth;
      const clip = add('clipPath', { id: clipId }, definitions);
      add('rect', { x: run.x, y: 0, width: endX - run.x, height: sparkHeight }, clip);
      add('use', {
        href: '#' + pathId,
        'clip-path': 'url(#' + clipId + ')',
        class: 'pv-spark-line pv-spark-role-' + run.role
      });
    }

    const point = series.points[index];
    const dotRole = runs.at(-1).role;
    add('circle', { cx: point.x, cy: point.y, r: 1.8, class: 'pv-spark-dot pv-spark-role-' + dotRole });
    return spark;
  }

  function updateTable(e, index, split, fullSet) {
    const sets = [[], []];
    let wins = 0;
    // Preserve the displayed criteria for the measured checkpoint while
    // the decision changes the roles of the same thirty programs.
    const bounds = index >= fullSetBoundary.checkpoint ? data.entryUpperBounds[data.receipts[index][4]] : null;
    winsLabel.textContent = bounds ? 'Confirmed below 1× (95% CI)' : 'Benchmarks below 1×';
    for (let i = 0; i < e[9].length; i += 2) {
      const key = e[9][i];
      const ratio = e[9][i + 1];
      const passing = (bounds ? bounds[key] : ratio) < 1;
      sets[cohortOf(key)].push({ key, name: titleFor(data.names[key]), ratio, passing });
      wins += passing;
    }
    parityProgress.setAttribute('aria-valuenow', wins);
    parityNotches.forEach((notch, i) => notch.classList.toggle('is-filled', i < wins));
    winsReadout.textContent = wins + '/' + parityNotches.length;
    overallReadout.textContent = display(fullSetRatios[index]);
    speedupReadout.textContent = display(fullSetRatios[0] / fullSetRatios[index]);
    const sorted = values => values.sort((a, b) => alphabetic.compare(a.name, b.name));
    const combined = fullSet ? sorted(sets.flat()) : [];
    const columns = fullSet ? [combined.slice(0,15),combined.slice(15)] : sets.map(sorted);
    for (const [cohort, set] of columns.entries()) {
      const role = cohort ^ split;
      tableHeadings[cohort].dataset.role = role;
      tableHeadings[cohort].querySelector('h3').textContent = roleNames[role];
      setMeans[cohort].textContent = display(e[7 + (cohort ^ e[5])]);
      const rows = set.map(({ key, name, ratio, passing }) => {
        const row = document.createElement('div');
        row.className = 'pv-benchmark pv-columns';
        row.classList.toggle('is-passing', passing);
        row.dataset.key = key;
        const label = document.createElement('span');
        label.textContent = name;
        const value = document.createElement('strong');
        value.className = 'tabular-nums';
        value.textContent = display(ratio);
        const check = document.createElement('span');
        check.className = 'pv-check';
        if (passing) {
          check.textContent = '✓';
          check.setAttribute('aria-label', bounds ? '95% confidence interval below C parity' : 'Below C parity');
        }
        row.append(label, sparkline(key, index, fullSet), value, check);
        return row;
      });
      groupTables[cohort].replaceChildren(...rows);
    }
  }

  function inspect(index, announce = false, decision = null) {
    const e = events[index];
    const split = decision?.split ?? e[5];
    const fullSet = isFullSet(index, decision);
    root.classList.toggle('pv-full-set', fullSet);
    workValue.textContent = workedHours.format((decision?.seconds ?? work[index]) / 3600);
    ordinal.textContent = '#' + String(index + 1).padStart(3, '0');
    label.textContent = data.messages[index];
    const receipt = data.receipts[index];
    const detail = receipt[2] + ' · 30/30 timed';
    updateTable(e, index, split, fullSet);
    shaReadout.textContent = receipt[4].slice(0, 10);
    evidence.href = sourceBase(receipt[0]) + encodeURI(receipt[1]);
    evidence.dataset.tooltip = (e[1] ? 'Published ' : 'Recorded ') + dateTime.format(absolute(e[0]));
    evidence.setAttribute('aria-label', 'Evidence for ' + data.labels[e[2]]);
    const legendSplit = fullSet ? events[fullSetBoundary.snapshot][5] : split;
    for (let cohort = 0; cohort < 2; cohort++) {
      const role = cohort ^ legendSplit;
      const assignment = cohort === 0 ? 'original optimization' : 'original holdout';
      roleLabels[cohort].textContent = legendNames[role] + (!fullSet && split ? ' (' + assignment + ')' : '');
      legendItems[cohort].dataset.role = role;
      legendItems[cohort].dataset.active = String(!fullSet || role === 0);
    }
    selectedValue.hidden = benchmark < 0;
    if (benchmark >= 0) {
      let sample = null;
      for (let i = 0; i < e[9].length; i += 2) {
        if (e[9][i] === benchmark) sample = e[9][i + 1];
      }
      selectedValue.textContent = titleFor(data.names[benchmark]) + ' · ' + roleNames[fullSet ? 0 : cohortOf(benchmark) ^ split]
        + ' · ' + (sample === null ? 'No timing in this result' : display(sample) + ' C');
    }
    if (announce) {
      const meanSummary = fullSet
        ? 'Full Set ' + display(fullSetRatios[index])
        : roleNames.map((name, role) => name + ' ' + (e[7 + role] == null ? 'mean unavailable' : display(e[7 + role]))).join(', ');
      announcement.textContent = when.textContent + ', ' + label.textContent + '. ' + detail + '. ' + meanSummary;
    }
  }

  function seek(index, announce = false, decision = null) {
    frame = Math.max(0, Math.min(index, events.length - 1));
    decisionFrame = decision;
    currentPeek = -1;
    if (!queued) play.textContent = frame === events.length - 1 ? 'Replay' : 'Play';
    slider.value = String(frame);
    slider.setAttribute('aria-valuetext', hours(work[frame]) + ' worked, result ' + (frame + 1) + ' of ' + events.length);
    draw(frame, frame, decision);
    highlightBoundary(frame, decision);
    inspect(frame, announce, decision);
  }

  const runTime = 37000;
  function stop() {
    if (queued) cancelAnimationFrame(queued);
    queued = 0;
    play.textContent = frame === events.length - 1 ? 'Replay' : 'Play';
  }
  function animate(now) {
    let progress = (now - playedAt + elapsedStart) / runTime;
    if (reducedMotion.matches) progress = Math.floor(progress * 45) / 45;
    if (progress >= 1) {
      seek(events.length - 1, true);
      stop();
      return;
    }
    const index = Math.max(frame, lowerBound(pace, progress, (x) => x) - 1);
    if (index !== frame) seek(index);
    queued = requestAnimationFrame(animate);
  }
  play.addEventListener('click', () => {
    if (queued) return stop();
    if (frame === events.length - 1) seek(0);
    playedAt = performance.now();
    elapsedStart = pace[frame] * runTime;
    play.textContent = 'Pause';
    queued = requestAnimationFrame(animate);
  });
  slider.addEventListener('input', () => {
    stop();
    seek(Number(slider.value), true);
    stop();
  });
  selector.addEventListener('change', () => {
    benchmark = Number(selector.value);
    const index = currentPeek < 0 ? frame : currentPeek;
    draw(frame, index);
    inspect(index, true);
  });
  figure.addEventListener('pointermove', (move) => {
    if (queued || move.pointerType === 'touch' || !geometry) return;
    const px = move.clientX - figure.getBoundingClientRect().left;
    const offset = view.left + (px - geometry.left) * (maximumPlottedTime - view.left) / (geometry.right - geometry.left);
    let index = Math.min(frame, lowerBound(plotted, offset, (seconds) => seconds, frame + 1));
    if (index > 0 && Math.abs(plotted[index - 1] - offset) < Math.abs(plotted[index] - offset)) index--;
    // Collapsed gaps can place several observations at one x coordinate.
    while (index < frame && plotted[index + 1] === plotted[index]) index++;
    if (index !== currentPeek) {
      currentPeek = index;
      draw(frame, index);
      inspect(index);
    }
  });
  figure.addEventListener('pointerleave', () => {
    if (currentPeek < 0) return;
    currentPeek = -1;
    draw(frame);
    inspect(frame);
  });
  const observer = new ResizeObserver(layout);
  observer.observe(figure);
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', layout);
  window.renderVideoFrame = (index, zoom = 1, overview = false, showDecision = false) => {
    const decision = showDecision ? boundaryAt.get(index) : null;
    setCamera(index, zoom, overview);
    seek(decision?.snapshot ?? index, false, decision);
    const visible = elements => elements.filter(node => node.getClientRects().length > 0);
    const visibleLegend = visible(legendItems);
    const visibleHeadings = visible([...tableHeadings, query('.pv-unified-heading')]);
    return {
      count: groupTables.map(table => table.children.length),
      legendText: visibleLegend.map(node => node.textContent),
      tableRoles: visibleHeadings.map(node => node.querySelector('h3').textContent),
      legendRoles: visibleLegend.map(node => Number(node.dataset.role)),
      legendActive: visibleLegend.map(node => node.dataset.active === 'true'),
      legendAnchors: visibleLegend.map(node => {
        const {x, y} = node.getBoundingClientRect();
        return [x, y];
      }),
      tableColors: visibleHeadings.map(node => getComputedStyle(node).borderTopColor),
      legendColors: visibleLegend.map(node => getComputedStyle(node.querySelector('.pb-swatch')).backgroundColor),
      tableRuleWidth: visibleHeadings.reduce((total, node) => total + node.getBoundingClientRect().width, 0),
      tableWidth: query('.pv-sets').getBoundingClientRect().width,
      work: when.textContent,
      label: label.textContent,
      wins: winsReadout.textContent,
      winsLabel: winsLabel.textContent,
      progress: [Number(parityProgress.getAttribute('aria-valuenow')), parityNotches.length],
      filled: parityNotches.filter(notch => notch.classList.contains('is-filled')).length,
      segmentsDrawn: parityNotches.every(notch => notch.offsetWidth > 10 && notch.offsetHeight === 9),
      numbersFit: [...root.querySelectorAll('.pv-benchmark strong, .pb-key strong')].every(number => number.scrollWidth <= number.clientWidth + 1),
      displayed: groupTables.map(table => [...table.children].map(row => row.querySelector('strong').textContent)),
      checks: groupTables.flatMap(table => [...table.children].filter(row => row.querySelector('.pv-check').textContent === '✓').map(row => Number(row.dataset.key))),
      colored: groupTables.flatMap(table => [...table.children].filter(row => row.classList.contains('is-passing')).map(row => Number(row.dataset.key))),
      sparks: [...root.querySelectorAll('.pv-spark')].map(spark => ({
        checkpoint: Number(spark.dataset.checkpoint),
        bands: [...spark.querySelectorAll('.pv-spark-line')].map(line => {
          const clipId = line.getAttribute('clip-path').slice(5, -1);
          const region = spark.querySelector('#' + clipId + ' rect');
          const start = Number(region.getAttribute('x'));
          return {
            start,
            end: start + Number(region.getAttribute('width')),
            color: getComputedStyle(line).stroke
          };
        }),
        endpoint: getComputedStyle(spark.querySelector('.pv-spark-dot')).fill
      })),
      bottom: [when, ordinal, shaReadout, label].map(node => {
        const { x, y } = node.getBoundingClientRect();
        return [x, y];
      }),
      meanColumns: visible([...setMeans]).map(node => node.textContent),
      cohortRow: Boolean(query('.pv-cohort')),
      overall: overallReadout.textContent,
      speedup: speedupReadout.textContent,
      speedupLabel: query('[data-speedup-label]').textContent,
      summaryFits: [overallReadout, speedupReadout].every(node => {
        const {right} = node.getBoundingClientRect();
        return node.scrollWidth <= node.clientWidth + 1 &&
          right <= query('.pv-snapshot-head').getBoundingClientRect().right + 1;
      }),
      fullSetLabel: query('[data-full-set-label]').textContent,
      fullSetLabelSize: parseFloat(getComputedStyle(query('[data-full-set-label]')).fontSize),
      rows: groupTables.map(table => [...table.children].map(row => Number(row.dataset.key))),
      sha: shaReadout.textContent,
      phaseMarkers: boundaryMarkers.map(marker => marker.classList.contains('is-active')),
      ordinal: ordinal.textContent,
      metadataFits: label.scrollWidth <= label.clientWidth + 1 &&
        [ordinal,shaReadout,label].every(node => node.parentNode === query('.pv-checkpoint')),
      xTicks: [...root.querySelectorAll('.pv-x-tick')].map(node => node.textContent),
      tickLabelXs: [...root.querySelectorAll('.pv-x-tick')].map(node => Number(node.getAttribute('x'))),
      tickMarks: [...root.querySelectorAll('.pv-x-mark')].map(node => ({
        x: Number(node.getAttribute('x1')),
        length: Number(node.getAttribute('y2')) - Number(node.getAttribute('y1')),
        width: Number(node.getAttribute('stroke-width')),
        opacity: Number(node.getAttribute('opacity'))
      })),
      yTicks: [...root.querySelectorAll('.pv-y-tick')].map(node => node.textContent),
      camera: {from:view.from,to:view.to,left:view.left,upper:10 ** view.logTop},
      plotLeft: geometry.left,
      plotRight: geometry.right,
      axesTitles: [query('.pv-y-title').textContent, query('.pv-x-title').textContent],
      scan: ['cx','cy','r'].map(attr => Number(sweepHead.getAttribute(attr))),
      phaseLabels: boundaryMarkers.filter(marker => marker.getAttribute('display') !== 'none').map(marker => {
        const {x,y,width} = marker.querySelector('text').getBBox();
        return [x,y,width];
      }),
      visiblePhases: boundaryMarkers.filter(marker => marker.getAttribute('display') !== 'none')
        .map(marker => Number(marker.dataset.boundaryMarker)),
      x: Number(sweepHead.getAttribute('cx'))
    };
  };
  seek(0);
  layout();
})();
